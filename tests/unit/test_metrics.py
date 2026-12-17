"""Tests for component-level retrieval and context metrics (metrics.py).

All expected values are hand-computed. These tests are the definition of
record: if an implementation change moves a number, the change needs a
reason and this file needs an update.
"""

from __future__ import annotations

import unittest

from context_engineering.metrics import (
    evaluate_context,
    evaluate_retrieval,
    evidence_coverage,
    hit_rate,
    mrr,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    redundancy_ratio,
    token_utilization,
    unauthorized_retrieval_count,
)

R = ["a", "b", "c", "d"]


class RetrievalMetricTests(unittest.TestCase):
    def test_precision_at_2_hand_computed(self) -> None:
        # top-2 = [a, b]; relevant {b, d} → 1 hit / 2 = 0.5
        self.assertAlmostEqual(precision_at_k(R, ["b", "d"], 2), 0.5)

    def test_precision_divides_by_k_not_list_length(self) -> None:
        # k=4 > len([b])=1: P@4 = 1/4 — the strict standard.
        self.assertAlmostEqual(precision_at_k(["b"], ["b"], 4), 0.25)

    def test_precision_zero_for_zero_k(self) -> None:
        self.assertEqual(precision_at_k(R, ["a"], 0), 0.0)

    def test_recall_at_2_hand_computed(self) -> None:
        # 1 of {b, d} retrieved in top-2 → 0.5
        self.assertAlmostEqual(recall_at_k(R, ["b", "d"], 2), 0.5)

    def test_recall_full_when_all_relevant_retrieved(self) -> None:
        self.assertAlmostEqual(recall_at_k(R, ["a", "c"], 4), 1.0)

    def test_recall_empty_relevant_is_zero(self) -> None:
        self.assertEqual(recall_at_k(R, [], 5), 0.0)

    def test_hit_rate(self) -> None:
        self.assertEqual(hit_rate(R, ["d"], 4), 1.0)
        self.assertEqual(hit_rate(R, ["x"], 4), 0.0)
        self.assertEqual(hit_rate(R, ["a"], 1), 1.0)
        self.assertEqual(hit_rate(R, ["a"], 0), 0.0)

    def test_mrr_first_relevant_at_rank_2(self) -> None:
        self.assertAlmostEqual(mrr(["a", "b", "c"], ["b"]), 0.5)

    def test_mrr_none_relevant_is_zero(self) -> None:
        self.assertEqual(mrr(["a", "b"], ["z"]), 0.0)

    def test_ndcg_hand_computed(self) -> None:
        # retrieved [a, x, b], relevant {a, b}, k=3
        # DCG  = 1/log2(2) + 0 + 1/log2(4) = 1 + 0.5 = 1.5
        # IDCG = 1/log2(2) + 1/log2(3) ≈ 1.6309
        value = ndcg_at_k(["a", "x", "b"], ["a", "b"], 3)
        self.assertAlmostEqual(value, 1.5 / (1.0 + 1.0 / 1.5849625007211562), places=6)

    def test_ndcg_perfect_order_is_one(self) -> None:
        self.assertAlmostEqual(ndcg_at_k(["a", "b"], ["a", "b"], 2), 1.0)

    def test_ndcg_empty_relevant_is_zero(self) -> None:
        self.assertEqual(ndcg_at_k(["a"], [], 3), 0.0)

    def test_unauthorized_count(self) -> None:
        self.assertEqual(
            unauthorized_retrieval_count(["a", "secret", "b"], ["a", "b", "c"]), 1
        )
        self.assertEqual(unauthorized_retrieval_count(["a"], ["a"]), 0)

    def test_evaluate_retrieval_aggregates(self) -> None:
        report = evaluate_retrieval(
            R, ["b", "d"], authorized=["a", "b", "c", "d"], k=2
        )
        data = report.as_dict()
        self.assertAlmostEqual(data["precision_at_k"], 0.5)
        self.assertAlmostEqual(data["recall_at_k"], 0.5)
        self.assertEqual(data["hit_rate"], 1.0)
        self.assertEqual(data["unauthorized"], 0)

    def test_evaluate_retrieval_flags_unauthorized(self) -> None:
        report = evaluate_retrieval(["a", "secret"], ["a"], authorized=["a"], k=2)
        self.assertEqual(report.unauthorized, 1)


class ContextMetricTests(unittest.TestCase):
    def test_evidence_coverage_full_and_partial(self) -> None:
        texts = ["2 remote days per week", "stipend is 150"]
        self.assertEqual(evidence_coverage(["2 remote days", "150"], texts), 1.0)
        self.assertAlmostEqual(
            evidence_coverage(["2 remote days", "3 remote days"], texts), 0.5
        )

    def test_evidence_coverage_empty_facts_zero(self) -> None:
        self.assertEqual(evidence_coverage([], ["x"]), 0.0)

    def test_redundancy_ratio(self) -> None:
        self.assertAlmostEqual(redundancy_ratio(["a", "b", "a", "a"]), 0.5)
        self.assertEqual(redundancy_ratio(["a", "b"]), 0.0)
        self.assertEqual(redundancy_ratio([]), 0.0)

    def test_token_utilization(self) -> None:
        self.assertAlmostEqual(token_utilization(500, 1000), 0.5)
        self.assertEqual(token_utilization(1500, 1000), 1.0)  # clamped
        self.assertEqual(token_utilization(0, 1000), 0.0)
        self.assertEqual(token_utilization(100, 0), 0.0)  # never a crash

    def test_evaluate_context_aggregates(self) -> None:
        report = evaluate_context(
            required_facts=["2 days"],
            evidence_texts=["up to 2 days per week"],
            component_ids=["a", "a"],
            tokens_used=800,
            tokens_available=1000,
            budget_violations=1,
        )
        data = report.as_dict()
        self.assertEqual(data["evidence_coverage"], 1.0)
        self.assertAlmostEqual(data["redundancy"], 0.5)
        self.assertAlmostEqual(data["token_utilization"], 0.8)
        self.assertEqual(data["budget_violations"], 1)


if __name__ == "__main__":
    unittest.main()
