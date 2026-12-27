"""Lexical retrieval: inverted index, BM25 scoring, filters, and RRF fusion
(Chapter 7, with extensions in Chapter 8).

Design decisions worth reading twice:

- Implemented from scratch (inverted index + BM25) so the mechanics are
  visible: document frequency, term saturation, length normalization.
  No vector database is used or needed at this corpus scale — Chapter 7
  explains when that changes.
- ``search`` accepts a ``predicate`` (a callable chunk -> bool). Access
  filtering MUST be applied through this mechanism BEFORE ranking, never
  by "hoping the model ignores" restricted results (Chapter 9).
- ``rrf_fuse`` implements Reciprocal Rank Fusion, the standard robust way
  to merge several ranked lists (e.g., lexical + semantic) without
  comparing incomparable score scales.

Limitations: BM25 is lexical — it cannot match synonyms or paraphrase
("time off" will not find "vacation"). Embedding-based retrieval fixes
that at the cost of a model dependency; the EmbeddingProvider boundary is
where an optional adapter would plug in (kept optional by design).
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field, replace
from typing import Callable, Optional

from .context import SourceRef

WORD_RE = re.compile(r"[a-z0-9]+")

#: Terms never added by query expansion: joining "policy" to "the and"
#: helps nobody. Override per call via ``expand_query(stop=...)``.
DEFAULT_EXPANSION_STOPWORDS = frozenset(
    "the a an and or of to in for is are be may must with on at if we you "
    "your their this that it as by from not no per up can will".split()
)


def tokenize(text: str) -> list:
    return WORD_RE.findall(text.lower())


@dataclass
class Chunk:
    """A retrievable unit: text + provenance + arbitrary metadata."""

    chunk_id: str
    text: str
    source: Optional[SourceRef] = None
    metadata: dict = field(default_factory=dict)


@dataclass
class RetrievedChunk:
    """A scored retrieval result."""

    chunk: Chunk
    score: float
    source: Optional[SourceRef] = None
    text: str = ""
    chunk_id: str = ""

    def __post_init__(self):
        if not self.source and self.chunk is not None:
            self.source = self.chunk.source
        if not self.text and self.chunk is not None:
            self.text = self.chunk.text
        if not self.chunk_id and self.chunk is not None:
            self.chunk_id = self.chunk.chunk_id


class LexicalIndex:
    """An inverted index with BM25 ranking over a fixed chunk list."""

    def __init__(self, chunks: list, k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = list(chunks)
        self.k1 = k1  # term-frequency saturation
        self.b = b    # length normalization
        self.doc_tokens: list = []
        self.doc_freq: dict = {}
        for chunk in self.chunks:
            tokens = tokenize(chunk.text)
            self.doc_tokens.append(tokens)
            for term in set(tokens):
                self.doc_freq[term] = self.doc_freq.get(term, 0) + 1
        self.n_docs = len(self.chunks)
        total = sum(len(toks) for toks in self.doc_tokens)
        self.avgdl = (total / self.n_docs) if self.n_docs else 0.0

    def _idf(self, term: str) -> float:
        df = self.doc_freq.get(term, 0)
        # BM25+ style non-negative idf
        return math.log(1.0 + (self.n_docs - df + 0.5) / (df + 0.5))

    def search(
        self,
        query: str,
        k: int = 5,
        predicate: Optional[Callable] = None,
    ) -> list:
        """Rank chunks against ``query``; return top ``k`` as RetrievedChunk.

        ``predicate`` filters candidate chunks BEFORE scoring — this is
        where access control plugs in (Chapter 9). If a predicate is given,
        chunks failing it are never scored, never ranked, never returned.
        """
        query_terms = set(tokenize(query))
        if not query_terms or self.n_docs == 0:
            return []

        candidates = [
            (i, chunk)
            for i, chunk in enumerate(self.chunks)
            if predicate is None or predicate(chunk)
        ]

        scored: list = []
        for i, chunk in candidates:
            tokens = self.doc_tokens[i]
            tf: dict = {}
            for tok in tokens:
                tf[tok] = tf.get(tok, 0) + 1
            dl = len(tokens)
            score = 0.0
            for term in query_terms:
                freq = tf.get(term, 0)
                if freq == 0:
                    continue
                idf = self._idf(term)
                norm = freq * (self.k1 + 1.0)
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / self.avgdl if self.avgdl else 1.0))
                score += idf * (norm / denom)
            if score > 0:
                scored.append((score, i, chunk))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return [RetrievedChunk(chunk=chunk, score=round(score, 4)) for score, _, chunk in scored[:k]]


def rrf_fuse(ranked_lists: list, k: int = 60, top_k: int = 5) -> list:
    """Merge several ranked lists of RetrievedChunk via Reciprocal Rank Fusion.

    Each item's fused score is the sum over lists of 1 / (k + rank + 1),
    with ``k`` typically 60. RRF needs no score normalization, which is
    exactly why it is the right default when merging, say, BM25 scores
    with cosine similarities from an optional embedding provider.
    """
    fused: dict = {}
    best: dict = {}
    for ranked in ranked_lists:
        for rank, item in enumerate(ranked):
            key = item.chunk_id or item.text
            fused[key] = fused.get(key, 0.0) + 1.0 / (k + rank + 1)
            if key not in best or item.score > best[key].score:
                best[key] = item
    ordered = sorted(fused.items(), key=lambda kv: kv[1], reverse=True)[:top_k]
    return [replace(best[key], score=round(score, 4)) for key, score in ordered]


def expand_query(
    query: str,
    index: LexicalIndex,
    k: int = 3,
    extra_terms: int = 3,
    stop: Optional[set] = None,
) -> str:
    """Pseudo-relevance feedback: expand a query with corpus-salient terms.

    Classic PRF, deterministic and transparent: fetch the top-``k`` BM25
    results for the query, extract their most discriminative terms
    (idf-weighted frequency, stopwords and original query terms
    excluded), and append the top ``extra_terms`` to the query string.

    When it helps: vocabulary mismatch where the corpus itself contains
    the join — asking for "per diem" when documents say "meal allowance"
    gains ground only if top results co-mention both. When it hurts:
    the top results are wrong, and expansion amplifies the error. Always
    compare expanded vs. original on your query set (the metrics lab).
    """
    if stop is None:
        stop = set(DEFAULT_EXPANSION_STOPWORDS)
    base_terms = set(tokenize(query))
    if not base_terms or index.n_docs == 0:
        return query
    top = index.search(query, k=k)
    if not top:
        return query

    term_scores: dict = {}
    for r in top:
        counts = Counter(tokenize(r.text))
        for term, freq in counts.items():
            if term in base_terms or term in stop or len(term) < 3:
                continue
            term_scores[term] = (
                term_scores.get(term, 0.0) + index._idf(term) * (1.0 + math.log(freq))
            )
    ranked_terms = sorted(term_scores.items(), key=lambda kv: (-kv[1], kv[0]))
    additions = [term for term, _ in ranked_terms[: max(0, extra_terms)]]
    if not additions:
        return query
    return query.rstrip() + " " + " ".join(additions)
