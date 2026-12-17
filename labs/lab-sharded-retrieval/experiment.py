#!/usr/bin/env python3
"""Lab — Sharded Retrieval and Partial Failure (runnable harness).

Compares unsharded BM25 against sharded scatter/gather on the same
queries, then demonstrates partial-shard failure and the visibility of
degradation. Deterministic; offline; a teaching simulator (see
src/context_engineering/sharded.py for the honest limitations).

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-sharded-retrieval/experiment.py
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTION_DRIFT = "sharded vs unsharded order drift will appear on: <predict>"
PREDICTION_FAILURE = "failing shard 0 will drop: <predict>"
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.corpus import load_chunks  # noqa: E402
from context_engineering.retrieval import LexicalIndex  # noqa: E402
from context_engineering.sharded import ShardedSearch  # noqa: E402

QUERIES = [
    "How many remote days per week are allowed?",
    "What is the vacation carryover rule?",
    "What is the daily meal allowance for international travel?",
    "How are feature flags named?",
]


def main() -> None:
    print(f"PREDICTION (drift):   {PREDICTION_DRIFT}")
    print(f"PREDICTION (failure): {PREDICTION_FAILURE}")
    print("=" * 74)
    chunks = load_chunks("datasets/synthetic/corpus")
    unsharded = LexicalIndex(chunks)
    sharded = ShardedSearch(chunks, n_shards=4)
    print(f"corpus: {len(chunks)} chunks across shards "
          f"{[(s, sharded.partition_size(s)) for s in sharded.shard_ids]}")
    print()

    print("== HEALTHY: sharded gather/merge vs unsharded BM25 (k=5) ==")
    for q in QUERIES:
        global_ids = [r.chunk_id for r in unsharded.search(q, k=5)]
        report = sharded.search(q, k=5)
        sharded_ids = [r.chunk_id for r in report.results]
        top1_match = global_ids[0] == sharded_ids[0] if global_ids and sharded_ids else None
        order_match = global_ids == sharded_ids
        print(f"  {q!r}")
        print(f"    unsharded top1: {global_ids[0] if global_ids else '-'}")
        print(f"    sharded   top1: {sharded_ids[0] if sharded_ids else '-'} "
              f"(top1 agree: {top1_match}, full order agree: {order_match})")

    print()
    print("== PARTIAL FAILURE: shard 0 down (k=5) ==")
    for q in QUERIES:
        report = sharded.search(q, k=5, failed_shards={0})
        print(f"  {report.summary()}")
        print(f"    top results: {[r.chunk_id for r in report.results][:3]}")

    print()
    print("== ALL SHARDS DOWN ==")
    report = sharded.search(QUERIES[0], k=5, failed_shards=set(sharded.shard_ids))
    print(f"  {report.summary()}")

    print("=" * 74)
    print("Deliverables: (a) why per-shard df statistics cause order drift;")
    print("(b) when tenant-aligned shards are SAFER than shared shards")
    print("(df of a rare term is an information-disclosure channel).")


if __name__ == "__main__":
    main()
