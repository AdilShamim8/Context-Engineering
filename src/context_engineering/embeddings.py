"""Dense and hybrid retrieval — the semantic side behind an interface.

The repository's retrieval baseline is lexical (BM25 + RRF in
``retrieval.py``). This module adds the dense side as a *teaching
implementation*, exactly aligned with Chapter 7's decision procedure:

- :class:`EmbeddingProvider` is the interface a real embedding model
  plugs into (same boundary the curriculum always taught).
- :class:`HashingEmbeddingProvider` is the built-in provider: a
  deterministic **synthetic** embedding built by token hashing. It is
  NOT a semantic model — it captures token overlap, nothing more. It
  exists so the cosine-search mechanics, dimension validation, caches,
  and hybrid fusion are runnable offline and testable in CI.
- :class:`CosineIndex` / :class:`DenseRetriever` implement exact cosine
  search returning the same ``RetrievedChunk`` objects as the lexical
  index, so the existing ``rrf_fuse`` hybrid path works unchanged.

Every synthetic embedding is labeled as such. When a real model is
attached, re-run the retrieval comparison lab and let the numbers speak;
the synthetic provider's numbers demonstrate MECHANICS, not semantic
quality.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

from .retrieval import RetrievedChunk, tokenize


class EmbeddingProvider:
    """Interface contract for embedding providers.

    A production provider wraps a real embedding model; implement
    ``embed`` and ``dimension``. All embeddings must be the same length
    as ``dimension`` — the index validates this and fails closed.
    """

    name: str = "abstract"
    version: str = "0"

    def embed(self, texts: list) -> list:
        raise NotImplementedError

    @property
    def dimension(self) -> int:
        raise NotImplementedError


class HashingEmbeddingProvider(EmbeddingProvider):
    """Deterministic synthetic embeddings via the hashing trick.

    SYNTHETIC — NOT SEMANTIC. Each token hashes to an index and a sign;
    contributions are summed and L2-normalized. Consequences worth
    teaching: identical texts embed identically; texts sharing tokens
    have positive cosine; unrelated texts hover near zero. No meaning is
    represented — swap in a real provider to measure semantic quality.
    """

    name = "synthetic-hashing"
    version = "1"

    def __init__(self, dimension: int = 64):
        if dimension <= 0:
            raise ValueError(f"dimension must be positive, got {dimension}")
        self._dimension = int(dimension)

    @property
    def dimension(self) -> int:
        return self._dimension

    def embed(self, texts: list) -> list:
        out = []
        for text in texts or []:
            vec = [0.0] * self._dimension
            for token in tokenize(text or ""):
                hashed = hash(token)
                index = hashed % self._dimension
                sign = 1.0 if (hashed // self._dimension) % 2 == 0 else -1.0
                vec[index] += sign
            norm = math.sqrt(sum(v * v for v in vec))
            if norm > 0.0:
                vec = [v / norm for v in vec]
            out.append(vec)
        return out


@dataclass
class CachedEmbeddingProvider(EmbeddingProvider):
    """Cache wrapper — embeddings are pure functions of (provider, text).

    Cache keys include the provider name and version so switching models
    (or versions) invalidates naturally: a stale-vector bug class that
    the retrieval literature paid dearly to learn.
    """

    provider: EmbeddingProvider = None
    _cache: dict = field(default_factory=dict, repr=False)

    @property
    def name(self) -> str:
        return f"cached:{self.provider.name}"

    @property
    def version(self) -> str:
        return self.provider.version

    @property
    def dimension(self) -> int:
        return self.provider.dimension

    def embed(self, texts: list) -> list:
        out = []
        for text in texts or []:
            key = (self.provider.name, self.provider.version, text)
            if key not in self._cache:
                embedded = self.provider.embed([text])[0]
                self._cache[key] = embedded
            out.append(self._cache[key])
        return out

    @property
    def cache_size(self) -> int:
        return len(self._cache)


def cosine_similarity(a: list, b: list) -> float:
    """Cosine of two equal-length vectors (0.0 for empty/all-zero)."""
    if len(a) != len(b):
        raise ValueError(f"dimension mismatch: {len(a)} vs {len(b)}")
    if not a:
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (na * nb)


class CosineIndex:
    """Exact cosine-similarity search over provider embeddings."""

    def __init__(self, texts: list, provider: EmbeddingProvider):
        if not texts:
            self._vectors = []
            self._texts = []
            self._provider = provider
            return
        vectors = provider.embed(texts)
        for vector in vectors:
            if len(vector) != provider.dimension:
                raise ValueError(
                    f"embedding dimension mismatch: expected {provider.dimension}, "
                    f"got {len(vector)} (provider {provider.name!r} is inconsistent)"
                )
        self._vectors = vectors
        self._texts = list(texts)
        self._provider = provider

    def search(self, query: str, k: int = 5) -> list:
        """Top-k (text, score) pairs, descending, ties by input order."""
        if k is None or k <= 0 or not self._vectors:
            return []
        query_vec = self._provider.embed([query])[0]
        return _cosine_rank(self._vectors, self._texts, query_vec, k)


def _cosine_rank(vectors, texts, query_vec, k):
    scored = [
        (cosine_similarity(query_vec, vec), i)
        for i, vec in enumerate(vectors)
    ]
    # Descending score; ties resolved deterministically by input order.
    scored.sort(key=lambda pair: (-pair[0], pair[1]))
    return [(texts[i], score) for score, i in scored[:k]]


class DenseRetriever:
    """Dense retrieval over chunks, ``RetrievedChunk``-compatible.

    Returns the same objects as ``LexicalIndex.search`` so lexical and
    dense rankings fuse directly through ``rrf_fuse`` (hybrid retrieval).
    """

    def __init__(self, chunks: list, provider: EmbeddingProvider):
        self._chunks = list(chunks)
        texts = [c.text for c in self._chunks]
        vectors = provider.embed(texts) if self._chunks else []
        for vector in vectors:
            if len(vector) != provider.dimension:
                raise ValueError(
                    f"embedding dimension mismatch: expected {provider.dimension}, "
                    f"got {len(vector)}"
                )
        self._vectors = vectors
        self._provider = provider

    def search(self, query: str, k: int = 5, predicate=None) -> list:
        """Rank chunks by cosine to the query; ``predicate`` filters first.

        The predicate runs BEFORE scoring — same access-control contract
        as the lexical index (Chapter 9: filters, not hopes).
        """
        if k is None or k <= 0 or not self._chunks:
            return []
        candidates = list(range(len(self._chunks)))
        if predicate is not None:
            candidates = [i for i in candidates if predicate(self._chunks[i])]
        if not candidates:
            return []
        query_vec = self._provider.embed([query])[0]
        scored = [
            (cosine_similarity(query_vec, self._vectors[i]), i) for i in candidates
        ]
        scored.sort(key=lambda pair: (-pair[0], pair[1]))
        return [
            RetrievedChunk(chunk=self._chunks[i], score=round(score, 4))
            for score, i in scored[:k]
        ]


def hybrid_search(
    lexical_results: list,
    dense_results: list,
    top_k: int = 5,
):
    """Fuse lexical and dense rankings with the existing RRF."""
    from .retrieval import rrf_fuse

    return rrf_fuse([lexical_results, dense_results], top_k=top_k)


def default_skills_root() -> Path:
    """Repository ``skills/`` directory (package-relative)."""
    return Path(__file__).resolve().parents[2] / "skills"
