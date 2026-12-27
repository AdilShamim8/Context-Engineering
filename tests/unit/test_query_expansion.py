"""Tests for pseudo-relevance feedback query expansion (Workstream C).

Expansion must be deterministic, bound to ``extra_terms``, never add
stopwords or original terms, and — the honest test — must not be
presented as universally beneficial: the test suite pins the mechanics,
the retrieval-metrics lab measures the effect on a query set.
"""

from __future__ import annotations

import unittest

from context_engineering.corpus import load_chunks
from context_engineering.retrieval import (
    DEFAULT_EXPANSION_STOPWORDS,
    LexicalIndex,
    expand_query,
    tokenize,
)


class ExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.chunks = load_chunks("datasets/synthetic/corpus")
        cls.index = LexicalIndex(cls.chunks)

    def test_deterministic(self) -> None:
        a = expand_query("What is the vacation carryover rule?", self.index)
        b = expand_query("What is the vacation carryover rule?", self.index)
        self.assertEqual(a, b)

    def test_original_query_preserved_as_prefix(self) -> None:
        query = "What is the vacation carryover rule?"
        expanded = expand_query(query, self.index)
        self.assertTrue(expanded.startswith(query))

    def test_additions_bounded(self) -> None:
        expanded = expand_query("travel meal allowance", self.index, extra_terms=2)
        added = set(tokenize(expanded)) - set(tokenize("travel meal allowance"))
        self.assertLessEqual(len(added), 2)

    def test_no_stopwords_or_original_terms_added(self) -> None:
        query = "How many remote days per week are allowed?"
        expanded = expand_query(query, self.index, extra_terms=5)
        added = set(tokenize(expanded)) - set(tokenize(query))
        self.assertFalse(added & set(DEFAULT_EXPANSION_STOPWORDS))

    def test_empty_and_unknown_queries_unchanged(self) -> None:
        self.assertEqual(expand_query("", self.index), "")
        self.assertEqual(expand_query("zzzqqqxxx", self.index), "zzzqqqxxx")

    def test_expansion_can_shift_ranking_measure_before_adopting(self) -> None:
        # PRF's documented failure mode, pinned as a regression example on
        # THIS corpus: "remote days" expansion pulls in travel-policy terms
        # ("diem", "meal" from per-diem documents that co-mention remote),
        # and the travel doc outranks the correct one. The original top-1
        # survives in the top-3 but is demoted. Lesson: expansion is a
        # candidate improvement, never a default — measure on your query
        # set (the retrieval-metrics lab) before adopting it.
        query = "How many remote days per week are allowed?"
        base_top = [r.chunk_id for r in self.index.search(query, k=3)]
        expanded = expand_query(query, self.index)
        expanded_top = [r.chunk_id for r in self.index.search(expanded, k=3)]
        self.assertIn(base_top[0], expanded_top)
        self.assertNotEqual(base_top, expanded_top)

    def test_custom_stop_set_respected(self) -> None:
        expanded = expand_query(
            "vacation carryover",
            self.index,
            extra_terms=5,
            stop={"vacation", "carryover", "policy", "days", "per", "year", "employees"},
        )
        added = set(tokenize(expanded)) - {"vacation", "carryover"}
        self.assertFalse(added & {"policy", "days", "per", "year", "employees"})


if __name__ == "__main__":
    unittest.main()
