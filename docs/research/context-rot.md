# Context Rot Research Suite — Report

> The six experiments from `src/context_engineering/research/`, run with `PYTHONPATH=src python -m context_engineering.research.runner`. Results JSON: [results.json](results.json). Every record is validated by the [research protocol](../../src/context_engineering/research/protocol.py) — question, hypothesis, configuration, seed, sample size, metrics, results, failure examples, limitations, and reproduction command are mandatory fields.

## Evidence discipline (read first)

| Class | Meaning | Used by |
|---|---|---|
| `deterministic_test` | Pipeline mechanics measured exactly — token counts, allocation outcomes, fact-marker coverage. Always reproducible offline. | E4, E5, E6 |
| `synthetic_simulation` | Model-behavior claims from the labeled illustrative attention profile — **NOT fit to any real model**. | E1, E2, E3 |
| `local_model` / `external_model` | Real-model runs (opt-in, provider-configured). **NOT RUN** in repository CI. | — |

Deterministic responders and simulations **cannot establish real-model context rot or reasoning performance** — these categories are never mixed into a leaderboard.

## E1 — Information placement

**Question:** does the decisive evidence's position change expected fact recovery? **Hypothesis:** a U-shaped profile (high at ends, lowest in the middle; the qualitative shape of Liu et al., 2023, arXiv:2307.03172).

**Result (synthetic):** U-shape confirmed across 21 positions × 5 repetitions — weight 1.0 at the ends, floor 0.55 in the middle. **The finding the suite actually teaches:** the protocol is executable and deterministic; the *magnitude* is invented on purpose (floor 0.55 is illustrative). Real-model verification is a provider run.

## E2 — Context length (the honest boundary)

**Question:** what does length change in a purely positional profile — and what can it NOT establish? **Result:** weakly attended positions grow in count (8→40 components) while their share stays ~⅓ constant; a fixed front-ish position **rises** from 0.61 to 0.91. **Finding:** a positional profile cannot reproduce length degradation — RULER-style length rot (arXiv:2404.06654) is a real-model phenomenon, and this experiment documents that boundary instead of faking a decline. Negative results are results.

## E3 — Context noise

**Question:** irrelevant vs redundant vs conflicting distractors around fixed evidence. **Result (synthetic):** all three dilute attention with count identically in this profile; the profile **cannot express wrong-answer adoption** — a conflicting "3 days" claim keeps full detection weight while flipping the answer. The documented gap: attention-style metrics measure detection, not adoption; conflict behavior needs a real model or a mechanical conflict check (which `memory.detect_conflicts` and the golden conflict cases provide).

## E4 — Compression strategies (deterministic)

**Question:** which strategy preserves required facts per token? **Result (measured):** on a 6-fact policy bundle, extractive and hierarchical strategies retain all 6 facts at a fraction of the full text's tokens; head truncation loses tail facts. Model-based compaction: **NOT RUN** (needs a live provider). **Limitation:** fact-marker presence ≠ semantic preservation (negation/scope can be lost while the marker survives).

## E5 — Selection strategies under budget (deterministic)

**Question:** which selection order retains the decisive document at 60 tokens? **Result (measured):** relevance, diversity, hybrid, and **priority-tagged** budget-aware allocation retain it; recency and default input order starve it. **The finding:** importance must be ENCODED (priority, relevance rank), never assumed from arrival order.

## E6 — Long-horizon continuity (deterministic)

**Question:** which conversation policy keeps an early hard constraint alive after 20 turns? **Result (measured):** full history keeps it at 20 components; sliding window **loses it by construction**; window+notes and compaction keep it at a fraction of the size. **Limitation:** presence in context is the measurable floor; compliance is model behavior.

## What this suite is for

Each experiment is a template for the real thing: fix the protocol fields, attach a real model behind the opt-in runner, and the records become real evidence — the suite's contribution is the discipline, not the synthetic numbers.

## Sources

- Liu et al., *Lost in the Middle* — https://arxiv.org/abs/2307.03172 (qualitative U-shape; profile parameters illustrative, not fit)
- Hsieh et al., *RULER* — https://arxiv.org/abs/2404.06654 (real length-evaluation protocol; the boundary E2 documents)
- Survey of context engineering — https://arxiv.org/abs/2507.13334 (acquisition/processing/management framing)
