# Lab — Retrieval Metrics and Configuration Comparison

> Time: ~40 minutes · Deterministic · Chapter tie-ins: 7, 8, 27 (metrics), upgrade Phase 7
> Success criterion: you can read a metrics table honestly — which number moved, why, and what it does NOT prove

## Objective

Benchmark three retrieval configurations (lexical BM25, synthetic dense, hybrid RRF) on the *same* corpus, query set, and fixed relevance judgments — then report component-level metrics per configuration: Precision@K, Recall@K, hit rate, MRR, nDCG@K.

## Run it

```bash
PYTHONPATH=src python labs/lab-retrieval-metrics/experiment.py
# or: PYTHONPATH=src python -m context_engineering.cli labs lab-retrieval-metrics
```

## Reading the table honestly

- **Lexical is the strong baseline** on this corpus (exact policy vocabulary). Beating it here is *supposed* to be hard.
- **Dense (SYNTHETIC)** uses the hashing provider: it captures token overlap, nothing more. Its numbers are a plumbing check and a lower bound — NOT semantic quality. Where it loses, that is the provider's ceiling, not dense retrieval's verdict.
- **Hybrid (RRF)** should rescue queries where one side's winner was right and the other's was wrong — watch the misses list shrink or not.

## Variations to try

- Change `K` (5 → 3 → 10): which metric moves first, precision or recall? Predict, then run.
- Add a paraphrase query to the fixtures (e.g. "How much PTO can I carry over?") — watch lexical miss and think about what a *real* dense provider would change.
- Swap the relevance prefix for one fixture to the *wrong* family and see which metrics catch your deliberate error (spoiler: none will — relevance judgments are ground truth, which is why their provenance matters).

## Definition of success

You can state: which configuration won which metric and *why*; what the synthetic dense numbers do and do not prove; and the evidence that would justify attaching a real embedding provider. Relevance judgments are fixed fixtures — teaching judgments, not production truth (the lab's own honesty note).
