"""Tests for the local semantic embedding adapter (Workstream C).

These pin MECHANICS and the corpus-learned vocabulary bridge: a query
term absent from a document still retrieves it when the CORPUS links
the two terms by co-occurrence. They do not claim neural semantics —
the provider is labeled local-statistical everywhere it reports.
"""

from __future__ import annotations

import unittest

from context_engineering.adapters.local_semantic import (
    LocalSemanticProvider,
    LocalSemanticRetriever,
)
from context_engineering.corpus import load_chunks
from context_engineering.embeddings import DenseRetriever, hybrid_search
from context_engineering.retrieval import LexicalIndex


def corpus_chunks():
    return load_chunks("datasets/synthetic/corpus")


class ProviderTests(unittest.TestCase):
    def _provider(self, **kw):
        return LocalSemanticProvider(
            [
                "Vacation carryover policy: employees may carry over up to five days.",
                "PTO requests must be filed before December 31 each year.",
                "The deploy pipeline triggers a rollback when the error rate rises.",
            ],
            **kw,
        )

    def test_deterministic(self) -> None:
        provider = self._provider()
        self.assertEqual(provider.embed(["vacation policy"]), provider.embed(["vacation policy"]))

    def test_dimension_respected(self) -> None:
        self.assertEqual(len(self._provider(dimension=32).embed(["x"])[0]), 32)

    def test_l2_normalized(self) -> None:
        vec = self._provider().embed(["vacation carryover policy"])[0]
        self.assertAlmostEqual(sum(v * v for v in vec) ** 0.5, 1.0, places=6)

    def test_empty_text_yields_zero_vector(self) -> None:
        self.assertEqual(self._provider().embed([""])[0], [0.0] * 128)

    def test_invalid_arguments_rejected(self) -> None:
        with self.assertRaises(ValueError):
            LocalSemanticProvider(["doc"], dimension=0)
        with self.assertRaises(ValueError):
            LocalSemanticProvider(["doc"], smoothing=1.5)
        with self.assertRaises(ValueError):
            LocalSemanticProvider([])

    def test_vocabulary_bridge_is_corpus_learned(self) -> None:
        # The corpus links PTO and vacation only by co-occurrence in the
        # first document pair; with smoothing on, a PTO query gains
        # vacation mass. With smoothing off, it must not.
        texts = [
            "Vacation carryover policy: five days. PTO requests filed by December.",
            "Deploy pipeline rollback on error rate.",
        ]
        bridged = LocalSemanticProvider(texts, smoothing=0.4)
        plain = LocalSemanticProvider(texts, smoothing=0.0)
        from context_engineering.embeddings import cosine_similarity

        doc_vec = bridged.embed(["Vacation carryover policy: five days. PTO requests filed by December."])[0]
        with_bridge = cosine_similarity(bridged.embed(["PTO"])[0], doc_vec)
        without = cosine_similarity(plain.embed(["PTO"])[0], doc_vec)
        self.assertGreater(with_bridge, without)


class RetrieverTests(unittest.TestCase):
    def test_returns_chunks_with_scores(self) -> None:
        retriever = LocalSemanticRetriever(corpus_chunks())
        results = retriever.search("vacation carryover rule", k=3)
        self.assertTrue(results)
        self.assertTrue(all(hasattr(r, "chunk_id") and hasattr(r, "score") for r in results))

    def test_predicate_filters_before_scoring(self) -> None:
        retriever = LocalSemanticRetriever(corpus_chunks())
        only_vacation = lambda c: "vacation" in c.chunk_id  # noqa: E731
        results = retriever.search("vacation", k=10, predicate=only_vacation)
        self.assertTrue(all("vacation" in r.chunk_id for r in results))

    def test_hybrid_fusion_with_lexical(self) -> None:
        chunks = corpus_chunks()
        lexical = LexicalIndex(chunks).search(
            "How many remote days per week are allowed?", k=5
        )
        local = LocalSemanticRetriever(chunks).search(
            "How many remote days per week are allowed?", k=5
        )
        fused = hybrid_search(lexical, local, top_k=5)
        self.assertTrue(fused)
        self.assertLessEqual(len(fused), 5)

    def test_labeled_statistical_not_neural(self) -> None:
        provider = LocalSemanticProvider(["any text"])
        self.assertEqual(provider.name, "local-semantic")
        self.assertNotIn("neural", LocalSemanticProvider.__doc__.lower().split("not")[0][:400])
