"""Tests for the sharded retrieval simulator (sharded.py).

Pins the architecture guarantees: partitions cover every chunk exactly
once, gather/merge is deterministic, failed shards degrade visibly, and
authorization predicates hold on EVERY shard (topology must not weaken
access control).
"""

from __future__ import annotations

import unittest

from context_engineering.corpus import load_chunks
from context_engineering.sharded import ShardedReport, ShardedSearch


def chunks():
    return load_chunks("datasets/synthetic/corpus")


class PartitionTests(unittest.TestCase):
    def test_every_chunk_lands_in_exactly_one_shard(self) -> None:
        search = ShardedSearch(chunks(), n_shards=4)
        total = sum(search.partition_size(s) for s in search.shard_ids)
        self.assertEqual(total, len(chunks()))

    def test_shard_ids_are_dense_and_sorted(self) -> None:
        search = ShardedSearch(chunks(), n_shards=4)
        self.assertEqual(search.shard_ids, [0, 1, 2, 3])

    def test_partitioning_is_deterministic(self) -> None:
        a, b = ShardedSearch(chunks(), 3), ShardedSearch(chunks(), 3)
        for shard_id in a.shard_ids:
            self.assertEqual(a.partition_size(shard_id), b.partition_size(shard_id))

    def test_more_shards_than_chunks_is_rejected_or_healthy(self) -> None:
        # Round-robin with n > len(chunks): non-empty shards only.
        search = ShardedSearch(chunks()[:2], n_shards=5)
        self.assertTrue(all(search.partition_size(s) > 0 for s in search.shard_ids))

    def test_invalid_shard_count_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ShardedSearch(chunks(), n_shards=0)

    def test_empty_corpus_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ShardedSearch([], n_shards=4)


class GatherMergeTests(unittest.TestCase):
    def test_healthy_search_returns_results(self) -> None:
        report = ShardedSearch(chunks(), n_shards=4).search(
            "How many remote days per week are allowed?", k=5
        )
        self.assertFalse(report.degraded)
        self.assertEqual(len(report.results), 5)
        self.assertTrue(all(hasattr(r, "chunk_id") for r in report.results))

    def test_results_are_unique_and_deterministic(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        r1 = sharded.search("vacation carryover rule", k=8)
        r2 = sharded.search("vacation carryover rule", k=8)
        self.assertEqual(
            [r.chunk_id for r in r1.results], [r.chunk_id for r in r2.results]
        )
        ids = [r.chunk_id for r in r1.results]
        self.assertEqual(len(ids), len(set(ids)))

    def test_scores_descend(self) -> None:
        report = ShardedSearch(chunks(), 4).search("remote work policy", k=6)
        scores = [r.score for r in report.results]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_empty_query_returns_empty_report(self) -> None:
        report = ShardedSearch(chunks(), 4).search("", k=5)
        self.assertEqual(report.results, [])
        self.assertFalse(report.degraded)

    def test_invalid_k_returns_empty(self) -> None:
        report = ShardedSearch(chunks(), 4).search("vacation", k=0)
        self.assertEqual(report.results, [])


class PartialFailureTests(unittest.TestCase):
    def test_failed_shard_degrades_visibly(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        report = sharded.search("vacation carryover rule", k=5, failed_shards={2})
        self.assertTrue(report.degraded)
        self.assertEqual(report.shards_failed, [2])
        self.assertEqual(report.shards_queried, 3)
        self.assertIn("DEGRADED", report.summary())

    def test_failed_shard_chunks_never_returned(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        report = sharded.search("vacation policy", k=10, failed_shards={0})
        self.assertFalse(
            any(sharded.shard_of(r.chunk_id) == 0 for r in report.results)
        )

    def test_all_shards_failed_yields_empty_degraded_report(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        report = sharded.search("vacation", k=5, failed_shards={0, 1, 2, 3})
        self.assertTrue(report.degraded)
        self.assertEqual(report.results, [])
        self.assertEqual(report.shards_queried, 0)

    def test_unknown_shard_id_rejected(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        with self.assertRaises(ValueError):
            sharded.search("vacation", k=5, failed_shards={99})


class AuthorizationTests(unittest.TestCase):
    def test_predicate_holds_on_every_shard(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        only_vacation = lambda c: "vacation" in c.chunk_id  # noqa: E731
        report = sharded.search("vacation", k=10, predicate=only_vacation)
        self.assertTrue(report.results)
        self.assertTrue(all("vacation" in r.chunk_id for r in report.results))

    def test_predicate_survives_partial_failure(self) -> None:
        sharded = ShardedSearch(chunks(), n_shards=4)
        only_vacation = lambda c: "vacation" in c.chunk_id  # noqa: E731
        report = sharded.search(
            "vacation", k=10, failed_shards={1, 3}, predicate=only_vacation
        )
        self.assertTrue(all("vacation" in r.chunk_id for r in report.results))


if __name__ == "__main__":
    unittest.main()
