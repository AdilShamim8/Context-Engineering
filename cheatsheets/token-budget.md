# Token and Budget Cheatsheet

> Chapter 2 (tokens) and Chapter 12 (budgeting) in decision form. `budget.py` implements these rules; `cli budget` prints the full allocation report on the demo bundle.

## Estimation quick rules

| Question | Rule |
|---|---|
| English text → tokens | ~0.75× word count (≈4 chars/token) — starting point only |
| Code | Higher than prose (whitespace, identifiers); calibrate per language |
| Non-English | Varies by language/script; never reuse English ratios |
| Exact numbers needed? | Use the target model's tokenizer; heuristic error is ±20% and unbounded on edge cases |
| When is a heuristic fine? | Planning, reserves, sanity checks — anything not billed or hard-cutoff |

**Verify, don't assume:** tokenizer versions change; re-calibrate estimators when the model changes. This repo's `tokens.py` documents its own error bars.

## Budget allocation rules

1. **Fixed costs first.** Instructions, tool definitions, pinned state — the request's skeleton — are reserved before anything competes.
2. **Priority decides drops.** Under pressure, drop lowest-priority first; never drop instructions or safety components to fit evidence in.
3. **Degrade in order, per kind.** Within a kind: truncate the tail → compress extractively (pinned facts survive) → drop. Truncation is the *last* resort for evidence, the *first* for logs/tool output.
4. **Report every drop.** An allocation that silently dropped content is a debugging trap; the report is part of the allocation (`budget.py` prints drop reasons).
5. **Leave headroom.** Budget for the response and for drift (estimator error); 100% utilization means one surprising input breaks the request.

## Reserves vs. proportional — pick per system

| Mode | When | Risk |
|---|---|---|
| Fixed reserves | Instructions/state must survive any load; safety-critical | Strands budget when a kind is quiet |
| Proportional | Unknown mix, maximize utilization | Starves minority kinds under pressure |
| Hybrid (reserve floor + proportional remainder) | Default production choice | Slightly more complex to reason about |

## Degradation ladder under contention (the order you shed)

1. Shed reranking / enhancement stages (quality dips, correctness intact)
2. Shrink candidate sets (fewer, safer selections)
3. Compress evidence extractively (pinned facts kept)
4. Truncate tool output / logs (heads kept)
5. Drop lowest-priority evidence entirely
6. **Fail loud** — refuse rather than answer without required evidence

**Never on the ladder:** access filtering, screening, pinned constraints, instructions.

## Numbers to memorize

- Context windows are model-specific and change; **check the provider docs, date the claim** (`references/references.md` policy).
- Attention is not uniform: **primacy/recency** effects are real and task-dependent — measure, don't assume (Ch. 13).
- Response tokens count against the same window as input: budget them explicitly.
- Cache savings depend on **prefix stability**: order stable content first (Ch. 16).

## One-line diagnostic

If a request unexpectedly exceeds budget: run `inspect`, read the drop report — the component that should have been compressed but wasn't is your bug.
