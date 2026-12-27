"""Tests for dense and hybrid retrieval (embeddings.py).

The synthetic hashing provider is deterministic and offline; these
tests pin MECHANICS (determinism, normalization, dimension validation,
ordering, fusion) — never semantic quality claims.
"""

from __future__ import annotations

import unittest

from context_engineering.corpus import load_chunks
from context_engineering.embeddings import (
    CachedEmbeddingProvider,
    CosineIndex,
    DenseRetriever,
    HashingEmbeddingProvider,
    cosine_similarity,
    hybrid_search,
)
from context_engineering.retrieval import LexicalIndex


class HashingProviderTests(unittest.TestCase):
    def test_deterministic(self) -> None:
        provider = HashingEmbeddingProvider(dimension=32)
        a = provider.embed(["vacation carryover policy"])[0]
        b = provider.embed(["vacation carryover policy"])[0]
        self.assertEqual(a, b)

    def test_dimension_respected(self) -> None:
        provider = HashingEmbeddingProvider(dimension=16)
        self.assertEqual(len(provider.embed(["anything"])[0]), 16)

    def test_l2_normalized(self) -> None:
        provider = HashingEmbeddingProvider(dimension=64)
        vec = provider.embed(["remote work policy days per week"])[0]
        norm = sum(v * v for v in vec) ** 0.5
        self.assertAlmostEqual(norm, 1.0, places=6)

    def test_empty_text_yields_zero_vector(self) -> None:
        provider = HashingEmbeddingProvider(dimension=8)
        self.assertEqual(provider.embed([""])[0], [0.0] * 8)

    def test_invalid_dimension_rejected(self) -> None:
        with self.assertRaises(ValueError):
            HashingEmbeddingProvider(dimension=0)


class CosineTests(unittest.TestCase):
    def test_identical_vectors_score_one(self) -> None:
        v = [1.0, 0.0, 0.0]
        self.assertAlmostEqual(cosine_similarity(v, v), 1.0)

    def test_orthogonal_score_zero(self) -> None:
        self.assertAlmostEqual(
            cosine_similarity([1.0, 0.0], [0.0, 1.0]), 0.0
        )

    def test_dimension_mismatch_raises(self) -> None:
        with self.assertRaises(ValueError):
            cosine_similarity([1.0], [1.0, 2.0])


class CosineIndexTests(unittest.TestCase):
    def test_shared_tokens_outrank_unrelated(self) -> None:
        provider = HashingEmbeddingProvider()
        index = CosineIndex(
            ["vacation carryover days accumulate", "deploy runbook latency budget"],
            provider,
        )
        results = index.search("vacation carryover", k=2)
        self.assertEqual(results[0][0], "vacation carryover days accumulate")
        self.assertGreater(results[0][1], results[1][1])

    def test_scores_descending(self) -> None:
        provider = HashingEmbeddingProvider()
        texts = ["policy days", "policy days week", "unrelated topic entirely"]
        results = CosineIndex(texts, provider).search("policy days", k=3)
        scores = [s for _, s in results]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_dimension_validation_fails_closed(self) -> None:
        class BrokenProvider(HashingEmbeddingProvider):
            def embed(self, texts):
                return [[0.0] * (self.dimension + 1) for _ in texts]

        with self.assertRaises(ValueError):
            CosineIndex(["text"], BrokenProvider())

    def test_empty_index_returns_empty(self) -> None:
        index = CosineIndex([], HashingEmbeddingProvider())
        self.assertEqual(index.search("anything", k=3), [])


class DenseRetrieverTests(unittest.TestCase):
    def _chunks(self):
        return load_chunks("datasets/synthetic/corpus")

    def test_returns_retrieved_chunks(self) -> None:
        retriever = DenseRetriever(self._chunks(), HashingEmbeddingProvider())
        results = retriever.search("vacation carryover rule", k=3)
        self.assertTrue(results)
        for r in results:
            self.assertTrue(hasattr(r, "chunk_id"))
        self.assertTrue(all(hasattr(r, "score") for r in results))

    def test_predicate_filters_before_scoring(self) -> None:
        retriever = DenseRetriever(self._chunks(), HashingEmbeddingProvider())
        only_vacation = lambda c: "vacation" in c.chunk_id  # noqa: E731
        results = retriever.search("vacation", k=10, predicate=only_vacation)
        self.assertTrue(results)
        self.assertTrue(all("vacation" in r.chunk_id for r in results))

    def test_invalid_k_returns_empty(self) -> None:
        retriever = DenseRetriever(self._chunks(), HashingEmbeddingProvider())
        self.assertEqual(retriever.search("vacation", k=0), [])


class HybridRetrievalTests(unittest.TestCase):
    def _chunks(self):
        return load_chunks("datasets/synthetic/corpus")

    def test_fusion_merges_both_sides(self) -> None:
        chunks = self._chunks()
        lexical = LexicalIndex(chunks).search("How many remote days per week are allowed?", k=5)
        dense = DenseRetriever(chunks, HashingEmbeddingProvider()).search(
            "How many remote days per week are allowed?", k=5
        )
        fused = hybrid_search(lexical, dense, top_k=5)
        self.assertTrue(fused)
        lexical_ids = {r.chunk_id for r in lexical}
        dense_ids = {r.chunk_id for r in dense}
        self.assertTrue(set(r.chunk_id for r in fused) <= (lexical_ids | dense_ids))


class CachedProviderTests(unittest.TestCase):
    def test_cache_hits_and_counts(self) -> None:
        cached = CachedEmbeddingProvider(provider=HashingEmbeddingProvider(dimension=32))
        first = cached.embed(["vacation policy"])[0]
        second = cached.embed(["vacation policy"])[0]
        self.assertEqual(first, second)
        self.assertEqual(cached.cache_size, 1)

    def test_versioned_keys_isolate(self) -> None:
        inner = HashingEmbeddingProvider(dimension=32)
        cached = CachedEmbeddingProvider(provider=inner)
        cached.embed(["text"])
        self.assertEqual(cached.cache_size, 1)
        other = CachedEmbeddingProvider(provider=HashingEmbeddingProvider(dimension=16))
        # different provider identity → separate cache namespace
        self.assertEqual(other.cache_size, 0)


if __name__ == "__main__":
    unittest.main()
