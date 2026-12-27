"""Local semantic embedding adapter — the roadmap's unfinished objective.

The repository's roadmap lists "local semantic retrieval adapter" as the
next iteration, and the mission asks for it explicitly. This module is
that adapter: a **corpus-statistical** embedding provider that runs
entirely offline, standard-library only, behind the same
:class:`~context_engineering.embeddings.EmbeddingProvider` interface as
the synthetic hashing provider and any real model provider.

What makes it "semantic" — and what doesn't:

- **Does:** TF-IDF weighting with corpus-learned document frequencies,
  plus SECOND-ORDER co-occurrence smoothing. A document about
  "vacation carryover" that co-occurs with "PTO" in the corpus gains
  "PTO" mass in its vector, so a "PTO" query can retrieve it — a real
  vocabulary bridge LEARNED FROM THIS CORPUS.
- **Doesn't:** know anything outside the corpus. "car" and "automobile"
  bridge only if the corpus itself connects them. No neural world
  knowledge, no cross-lingual anything.

Honest label for reports: **local-statistical, not neural**. When a real
embedding model is attached behind the same interface, re-run the
retrieval-metrics lab and compare — this provider is the offline floor,
not the ceiling.
"""

from __future__ import annotations

import math
from collections import Counter

from ..embeddings import EmbeddingProvider
from ..retrieval import tokenize


class LocalSemanticProvider(EmbeddingProvider):
    """TF-IDF + co-occurrence-smoothed embeddings, learned from a corpus.

    Parameters
    ----------
    corpus_texts:
        The corpus the provider learns from (idf weights and
        co-occurrence statistics). Queries are embedded with the SAME
        learned statistics — that is the point.
    dimension:
        Output vector width (hash-compressed, fixed).
    smoothing:
        Weight of second-order co-occurrence mass. 0.0 disables the
        semantic bridge (pure TF-IDF hashing); 0.3–0.5 are useful
        teaching values.
    """

    name = "local-semantic"
    version = "1"

    def __init__(self, corpus_texts: list, dimension: int = 128, smoothing: float = 0.4):
        if dimension <= 0:
            raise ValueError(f"dimension must be positive, got {dimension}")
        if not 0.0 <= smoothing <= 1.0:
            raise ValueError(f"smoothing must be in [0, 1], got {smoothing}")
        if not corpus_texts:
            raise ValueError("local semantic provider needs a non-empty corpus to learn from")
        self._dimension = int(dimension)
        self._smoothing = float(smoothing)
        self._learn(corpus_texts)

    # -- learning ---------------------------------------------------------

    def _learn(self, corpus_texts: list) -> None:
        docs = [tokenize(t) for t in corpus_texts]
        doc_freq: Counter = Counter()
        for terms in docs:
            doc_freq.update(set(terms))
        n_docs = len(docs)
        self._idf = {
            term: math.log((n_docs + 1) / (df + 1)) + 1.0
            for term, df in doc_freq.items()
        }

        # Second-order: which terms co-occur within documents, how often.
        co: Counter = Counter()
        for terms in docs:
            for a in set(terms):
                for b in set(terms):
                    if a != b:
                        co[(a, b)] += 1
        # Normalize into association strengths per term.
        assoc: dict = {}
        for (a, b), count in co.items():
            assoc.setdefault(a, {})[b] = count / (doc_freq[a] * doc_freq[b]) ** 0.5
        self._assoc = assoc

    def _vector(self, text: str) -> list:
        terms = tokenize(text)
        if not terms:
            return [0.0] * self._dimension
        weights: dict = {}
        for term, count in Counter(terms).items():
            idf = self._idf.get(term, 1.0)
            weights[term] = (1.0 + math.log(count)) * idf
            # Second-order smoothing: pull in co-occurring corpus terms.
            if self._smoothing > 0.0:
                for neighbor, strength in self._assoc.get(term, {}).items():
                    if neighbor not in weights:
                        weights[neighbor] = self._smoothing * strength * weights[term]
        vec = [0.0] * self._dimension
        for term, weight in weights.items():
            index = hash(term) % self._dimension
            sign = 1.0 if (hash(term) // self._dimension) % 2 == 0 else -1.0
            vec[index] += sign * weight
        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0.0:
            vec = [v / norm for v in vec]
        return vec

    # -- EmbeddingProvider interface --------------------------------------

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed(self, texts: list) -> list:
        return [self._vector(t) for t in (texts or [])]


class LocalSemanticRetriever:
    """Convenience wrapper: corpus in, dense retrieval out.

    Same output contract as ``DenseRetriever`` (``RetrievedChunk`` list),
    so it drops into the existing hybrid RRF path unchanged:

        hybrid = hybrid_search(lexical.search(q, k), local.search(q, k))
    """

    def __init__(self, chunks: list, dimension: int = 128, smoothing: float = 0.4):
        from ..embeddings import DenseRetriever

        self.provider = LocalSemanticProvider(
            [c.text for c in chunks], dimension=dimension, smoothing=smoothing
        )
        self._inner = DenseRetriever(chunks, self.provider)

    def search(self, query: str, k: int = 5, predicate=None) -> list:
        return self._inner.search(query, k=k, predicate=predicate)
