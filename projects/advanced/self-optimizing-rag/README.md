# Project — Self-Optimizing RAG with DSPy (Advanced)

> Tier: Advanced · Prerequisites: Parts VII + the [DSPy track](../../../docs/advanced-tracks/dspy.md) · Builds on: `adapters/dspy_track.py`, `evaluation.py`, `citations.py` · Upgrade Phase 10, Project 3

## Problem statement

Take the Nimbus QA program and make it *improvable with evidence*: baseline → (optional, opt-in) optimization on the train split → held-out evaluation — with leakage structurally refused and every live-model result marked with provenance or **NOT RUN**.

## Architecture

```text
golden cases → deterministic split (id hash)
   train ──→ program → evaluate_answer ──→ optimize (train only!)
   test  ──→ program → evaluate_answer ──→ held-out report
citation IDs from every answer → citations.validate_citations (canonical)
```

The program boundary is fixed by `NIMBUS_QA_SIGNATURE`: `(question, authorized_evidence) → (answer, citation_ids)`.

## The system to build

1. **Baseline (offline, required):** `run_experiment()` from `dspy_track` — deterministic program, both splits, 14/14 expected. This is your control group; every later claim compares against it.
2. **Quality fixtures (required):** extend the case set with the query shapes that plausibly challenge a model: paraphrases ("PTO carryover"), multi-hop ("can I work remotely while on an international trip?") and conflict pairs — write the golden expectations BEFORE any optimization, and version them with the corpus.
3. **Model program (opt-in):** `model_program_factory` behind provider configuration; budgeted, recorded, never in CI.
4. **Optimization (opt-in):** few-shot bootstrapping first; GEPA-style reflection only if few-shot plateaus AND the failure breakdown says the gap is instructional. `optimize()` refuses leakage — by API, not by discipline.
5. **Held-out report (always):** train vs test scores, side by side, with the split printed. If test < train materially, say so — that gap IS the finding.

## Deliverables

The extended golden set (committed, versioned), the offline baseline report, and — only if you ran live — the provenance-stamped results table (provider, model version, date, token/cost totals). Otherwise the table says NOT RUN, and the protocol section explains how anyone could reproduce it.

## Security and reliability trade-offs

Optimization amplifies your metric: validate the metric first (category-level, canonical citations) or you will optimize toward confidently wrong. Never optimize on held-out cases; never hardcode expected answers into prompts — the leakage guard raises, and so should your review.

## Evaluation

`evaluate_answer` per split with `authorized_sources` wired; `validate_citations` on every answer. Success: the held-out number exists, is honest (including "the optimized program was not better"), and the whole experiment is reproducible offline by anyone with the repo.

## Extension exercises

1. Add answer-level grounding checks (required facts present in the *cited* evidence, not just the answer) and report the difference.
2. Measure token cost per optimization step; at what budget does few-shot stop being the right default?
