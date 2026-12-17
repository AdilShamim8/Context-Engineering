# Project — Context Engineering Playground (Intermediate)

> Tier: Intermediate · Prerequisites: Parts I–III + VII · Builds on: `budget.py`, `assembly.py`, `evaluation.py`, `metrics.py`, `failures.py` · Upgrade Phase 10, Project 1

## Problem statement

Build the tool you wish you had in every debugging session: given a scenario (component bundle + budget + question), render **exactly what the pipeline decided** — allocation fates, assembled spans, ordering, citations, metrics — as a readable, before/after comparison. Deterministic scenarios in, real metrics out; every simulated value labeled.

## Architecture

```text
scenario JSON (bundle + budget + query)
   → allocate → assemble → respond (deterministic)
   → render: fates table, span map, metrics, citations
   → optional "what-if": change one knob, diff the two renders
```

## The system to build

1. **Scenario loader** — a small JSON format: components (kind, trust, priority, content), budget, question. Ship five deterministic scenarios: comfortable, tight, impossible, distractor-heavy, poisoned-evidence.
2. **The renderer** — for each scenario print: (a) the allocation report with reasons; (b) the assembled request with span markers (which component lives where); (c) the answer with canonical citations; (d) `metrics.evaluate_context(...)` numbers — coverage, redundancy, utilization — labeled "measured".
3. **The what-if diff** — one knob per run (`--total`, `--strategy`, drop one component); output the before/after side by side. The diff IS the teaching surface.
4. **Failure tour mode** — a `--failures` flag that runs the twelve failure fixtures ([failures.py](../../../src/context_engineering/failures.py)) through the same renderer, before/after mitigation.
5. **Honesty rules** — any value that is simulated rather than measured carries the label; the deterministic responder's answers are exactly that (deterministic), never presented as model quality.

## Deliverables

The playground (CLI script over the library), the five scenarios, and a README screenshot-free walkthrough (the renders ARE the screenshots). Plus the what-if diff for one scenario with a one-paragraph interpretation.

## Security and reliability trade-offs

Poisoned scenarios render the screening findings and the wrapped content — the playground must *show* containment, not just claim it. Budget numbers are estimates (the heuristic tokenizer) — say so where you print them.

## Evaluation

Determinism test: same scenario, byte-identical render (this is your regression pin). Metric sanity: the five scenarios' utilization numbers hand-checked once. Success: a teammate can diagnose a dropped component by reading your render, without touching the code.

## Extension exercises

1. Add a scenario pack for the multi-tenant lab's cache attack and render the leak the governance key prevents.
2. Export renders as JSON and build the same views into a small static page (the [website](../../../docs/website/index.html) already has the budget demo — extend its pattern).
