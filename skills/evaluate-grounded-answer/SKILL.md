---
name: evaluate-grounded-answer
description: Evaluate answers against golden cases with exact canonical citation validation, per-category results, and honest abstention checks.
when_to_use: when gating a change, building an evaluation report, or diagnosing which behavior category regressed.
version: 1
---

# Evaluate Grounded Answers

## Purpose

Score answers by behavior category, not aggregate vibes — with citations checked exactly (ID correctness), not by substring.

## Procedure

1. Run the suite: `python -m context_engineering.cli evaluate` — 14 cases, five categories (ordinary, conflict, no-evidence, authorization pairs, injection adjacency).
2. Read failures BY LEVEL: missing fact = grounding failure; missing source = citation/retrieval failure; "answered instead of refusing" = access or sufficiency failure.
3. For citation correctness beyond the suite: `citations.validate_citations(citations, expected, authorized_sources=...)` — fabricated, duplicate, ambiguous, and cross-tenant IDs are all detectable now.
4. Ablate before believing any improvement: `evaluation.ablate` with a written hypothesis, category-level results (Ch. 28).

## Failure modes

- Green suite, unhappy users: the suite misses a category — harvest the complaint as a new case before touching code.
- Cases generated from system outputs: circular — they pin current behavior, good or bad.

## Verification

```bash
PYTHONPATH=src python -m context_engineering.cli evaluate
```

See [metric definitions](references/metric-definitions.md) before quoting any number from this skill.
