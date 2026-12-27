---
name: inspect-context-budget
description: Inspect exactly what a request assembles and how the token budget allocates it, with per-component fates and drop reasons.
when_to_use: when debugging why something was truncated or dropped, before a deploy, or when explaining allocation decisions to a reviewer.
version: 1
---

# Inspect Context Budget

## Purpose

The assembled request is the ground truth of every wrong answer (Ch. 4). This skill makes it visible — components, fates, spans, drops, reasons.

## Procedure

1. `python -m context_engineering.cli budget` — the allocation report: every component included/truncated/dropped WITH a reason. Read the reasons before the numbers.
2. `python -m context_engineering.cli inspect --mark-spans` — the exact assembled text with component boundaries. Find the buried component; position is usually the bug (Ch. 13).
3. Predict before running: which component gets cut at a given `--total`? Calibration is the skill (Lab 13).
4. Find the cliff: binary-search the total at which (a) low-priority evidence drops, (b) the tool result truncates, (c) instructions fail. The three thresholds are the budget's real shape.

## What to look for

- Drop reasons that don't match the priorities — a real allocator bug, file it with the report attached.
- Truncation without a marker — silent truncation is a Ch. 14 violation.
- Instructions or safety components in the drop list — never acceptable; fail loud instead.

## Verification

```bash
PYTHONPATH=src python -m context_engineering.cli budget --total 1500
PYTHONPATH=src python -m context_engineering.cli inspect --mark-spans
```

Note: a scripts/ directory would hold runnable helpers in a full agent runtime; this teaching registry never executes skill scripts — loading is read-only by design.
