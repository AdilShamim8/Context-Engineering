# Metrics That Matter Cheatsheet

> The honest measurement guide for context systems: what to track, what each hides, and the guard pairs that make it safe.

## Core metrics and their blind spots

| Metric | What it tells you | What it hides | Pair it with |
|---|---|---|---|
| Answer accuracy (per category) | Grounded correctness | Refusal quality — you can be accurate on what you answer and refuse wrongly | Refusal precision/recall |
| Citation rate | Grounding discipline | Citation *correctness* (right source? current version?) | Source-version checks |
| Refusal rate | Honesty posture | Over-refusal (safety theater) | Answerable-question pass rate |
| Retrieval recall@k | Evidence availability | Whether the *right* chunk ranked high enough to be selected | Selection-win rate |
| Tokens/request | Cost | Composition (fixed vs. volatile vs. cacheable) | Per-kind breakdown + cache hit rate |
| p50 latency | Typical experience | Degradation moments | p95/p99 + rung-transition counts |
| Grounding score | Evidence-answer alignment | Over-claim beyond evidence | Forbidden-content checks |
| Cache hit rate | Efficiency | Wrongness of hits (staleness/access) | Cache-invalidation audit |

## The golden rule of aggregation

**Never report a mean without its categories.** Every aggregate above can rise while a critical behavior (refusals, authorizations, injection containment) silently degrades. Category-level reporting is not extra work; it is the report.

## Trend metrics (the early-warning set)

- Refusal-rate drift week-over-week (context decay or corpus rot)
- Evidence-per-answer drift (selection quality)
- Cache-miss spikes after deploys (ordering or key changes)
- Golden-suite category times-to-fail after model updates (canary for drift)

## Anti-metrics (tracking these causes harm)

- "Prompt quality score" (unmeasurable; rewards prompt churn)
- Raw usage without quality (rewards confident wrong answers)
- Model-vs-model win rates without controlled order (position bias)

## One-line summary

A metric earns its place by having a *named failure it would catch* — anything else is dashboard decoration.
