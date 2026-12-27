#!/usr/bin/env python3
"""Lab — Retrieval Metrics and Configuration Comparison (runnable harness).

Benchmarks three retrieval configurations on the SAME corpus and query
set with FIXED relevance judgments, then reports component-level metrics
(P@K, R@K, hit rate, MRR, nDCG@K) per configuration and per query.

Honesty notes (the lab teaches these by doing):
- Dense results use the SYNTHETIC hashing provider — they demonstrate
  mechanics and plumbing, NOT semantic quality. Treat dense numbers as a
  lower bound until a real embedding provider is attached.
- The relevance judgments below are fixed fixtures chosen for the corpus;
  they are teaching judgments, not human-labeled production truth.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-retrieval-metrics/experiment.py
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTION = "hybrid vs lexical: <predict which metric moves and how>"
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.corpus import load_chunks  # noqa: E402
from context_engineering.embeddings import (  # noqa: E402
    DenseRetriever,
    HashingEmbeddingProvider,
    hybrid_search,
)
from context_engineering.metrics import evaluate_retrieval  # noqa: E402
from context_engineering.retrieval import LexicalIndex  # noqa: E402

K = 5

#: Fixed query fixtures: (query, relevant chunk-id prefix).
#: Chunk ids look like "hr-vacation-v3-c02"; the prefix pins the family.
FIXTURES = [
    ("How many remote days per week are allowed?", "hr-remote-work-v2"),
    ("What is the vacation carryover rule?", "hr-vacation-v3"),
    ("What is the daily meal allowance for international travel?", "finance-travel-policy"),
    ("How are feature flags named?", "feature-flags-guide"),
    ("What happens if the error rate rises during a rollout?", "engineering-deployment"),
    ("What is the quarterly wellness stipend?", "benefits-faq"),
    ("How long do we keep customer data?", "data-retention-schedule"),
    ("When does a refund need approval?", "support-playbook"),
]


def relevant_ids(chunks, prefix: str) -> list:
    return [c.chunk_id for c in chunks if c.chunk_id.startswith(prefix)]


def average(numbers: list) -> float:
    return round(sum(numbers) / len(numbers), 4) if numbers else 0.0


def main() -> None:
    print(f"PREDICTION: {PREDICTION}")
    print("=" * 74)
    chunks = load_chunks("datasets/synthetic/corpus")
    lexical = LexicalIndex(chunks)
    dense = DenseRetriever(chunks, HashingEmbeddingProvider())

    configs = {
        "lexical (BM25)": lambda q: lexical.search(q, k=K),
        "dense (SYNTHETIC)": lambda q: dense.search(q, k=K),
        "hybrid (RRF)": lambda q: hybrid_search(lexical.search(q, k=K), dense.search(q, k=K), top_k=K),
    }

    for label, search_fn in configs.items():
        rows = []
        for query, prefix in FIXTURES:
            retrieved = [r.chunk_id for r in search_fn(query)]
            relevant = relevant_ids(chunks, prefix)
            rows.append(evaluate_retrieval(retrieved, relevant, k=K))
        print(f"\n== {label} (k={K}, {len(FIXTURES)} queries) ==")
        print(
            f"  P@{K}={average([r.precision_at_k for r in rows])}  "
            f"R@{K}={average([r.recall_at_k for r in rows])}  "
            f"hit={average([r.hit_rate for r in rows])}  "
            f"MRR={average([r.mrr for r in rows])}  "
            f"nDCG@{K}={average([r.ndcg_at_k for r in rows])}"
        )
        misses = [
            q for (q, prefix), row in zip(FIXTURES, rows) if row.hit_rate == 0.0
        ]
        if misses:
            print(f"  total misses: {misses}")

    print()
    print("Reading the table:")
    print("  - lexical is the honest baseline; it should be hard to beat on")
    print("    exact-policy vocabulary (this corpus is exactly that).")
    print("  - dense-SYNTHETIC captures token overlap only; where it loses,")
    print("    that is the hashing provider's ceiling, not dense retrieval's.")
    print("  - hybrid fuses ranks (RRF): watch it rescue misses where one")
    print("    side's winner was right.")
    print("Deliverable: one paragraph — which configuration wins on which")
    print("metric, and what evidence would justify attaching a REAL dense")
    print("provider (the upgrade path this lab exists to measure).")


if __name__ == "__main__":
    main()
