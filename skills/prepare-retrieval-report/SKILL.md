---
name: prepare-retrieval-report
description: Produce a component-level retrieval and context metrics report with hand-checkable definitions and category-level results.
when_to_use: when comparing retrieval configurations, justifying a reranker, or reporting quality per category to stakeholders.
version: 1
---

# Prepare Retrieval Report

## Purpose

Make retrieval claims with measured, per-metric evidence — the metrics that matter, not dashboard decoration.

## Procedure

1. Fix the query set and relevance judgments BEFORE touching configuration (leakage discipline).
2. Compute per query, then aggregate: `metrics.evaluate_retrieval(retrieved, relevant, authorized, k)` — Precision@K, Recall@K, hit rate, MRR, nDCG@K, unauthorized count.
3. Add context-level metrics for the assembled request: `metrics.evaluate_context(...)` — evidence coverage, redundancy, token utilization, budget violations.
4. Report per category and per metric — a table where every row names its definition. Averages alone hide refusal and authorization regressions.
5. Compare configurations on the SAME query set: baseline BM25 vs hybrid vs hybrid+rerank; state regressions, not just wins.

## Failure modes

- Tuning on the evaluation set — hold it out; optimize on train, report on the held-out set only.
- "Improved" aggregate with a worse worst case — report the per-category minimums.
- Unauthorized count > 0 anywhere — stop; that is a security finding, not a metric.

## Verification

```bash
PYTHONPATH=src python labs/lab-retrieval-metrics/experiment.py
```

The lab runs the metrics on the Nimbus corpus with fixed relevance fixtures; reproduce its numbers by hand once, then trust the tooling.
