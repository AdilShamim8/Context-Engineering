# Project — Cost and Latency Auditor (Intermediate)

> Tier: Intermediate · Prerequisites: Parts III, VII, VIII (Chapters 12, 16, 29, 31)
> Builds on: `budget.py`, `observability.py`, `pipeline.py` · Tests to extend: `test_observability.py`, `test_pipeline.py`

## Objective

Build the instrument that answers the question every context system eventually faces: *where do the tokens and milliseconds actually go?* A cost-and-latency auditor that, given a bundle of requests (or a session replay), produces a per-stage, per-component-kind accounting: token totals, cache-hit rates under a chosen caching scheme, compression savings under a chosen policy, and the per-stage time report — plus the one-page recommendation the numbers support.

This project is the [evaluation cheatsheet](../../../cheatsheets/evaluation.md) turned into a tool: you cannot optimize what you refuse to measure, and "the prompt is too big" is not a diagnosis.

## The system to build

1. **Trace ingestion.** Take the stage traces your pipeline already emits (`observability.py`) — structure, not content — and aggregate them: tokens per component kind per stage, allocation outcomes (included/truncated/dropped), screening decisions, refusal counts by category.
2. **Cache simulation.** Implement three caching schemes over the same request stream — exact-match, prefix (with a stable-prefix detector: system prompt + tool definitions first), and a *governance-keyed* semantic cache (question + corpus version + access class) — and report hit rates and the near-miss cases where the semantic cache *would* have been wrong (different access class, superseded corpus version). That wrongness count is the project's punchline.
3. **Compression accounting.** Run the same stream with compression off vs. extractive-on (`compression.py`) and report per-kind savings and the golden-suite category deltas — cost savings that break refusal behavior are not savings.
4. **The recommendation.** One page, numbers-first: the three cost drivers, the two changes with the best quality-preserving savings, and the measurement that would validate each before rollout. This page is the deliverable graders (and managers) actually read.

## Worked example to reproduce first

```bash
PYTHONPATH=src python -m context_engineering.cli ask "How many remote days per week are allowed?" --show-trace
```

The trace prints stage timings and token accounting for one request. Your auditor generalizes this to N requests. Start by making the single-request numbers aggregate correctly — the multi-request view is where the insights (and bugs) live.

## Deliverables

1. The auditor tool (CLI subcommand or standalone script) over the golden-suite request stream.
2. The report: per-stage token/time table, cache-scheme comparison, compression ablation.
3. The recommendation page with its evidence, and the honest "what this audit cannot see" section (model-side latency, provider-side caching effects — mark them as out of instrument scope).

## Definition of success

You can defend every number in the recommendation from a trace, and the audit changed your mind about at least one "obvious" optimization (the classic: prefix caching saves less than expected because history sits before evidence in the current ordering — and *ordering* is the fix, not caching).
