# Pipeline and Reliability Cheatsheet

> Chapters 10 (lifecycle) and 30 (reliability) in decision form. `pipeline.py` implements the stage pattern; the hardening tests pin the ladder.

## The lifecycle, with defect homes

| Stage | Typical defect | First check |
|---|---|---|
| Identify candidates | Missing source | Manifest coverage |
| Retrieve/filter | Stale or restricted content | Version + access predicates |
| Select | Distractor won | Selection trace, rank inputs |
| Budget | Silent truncation | Allocation report drop reasons |
| Assemble | Buried/mislabeled content | `inspect` spans |
| Respond | Refusal or over-claim | Coverage threshold, citations |
| Observe | Blind spots | Trace completeness per stage |

Most "model problems" are stage defects; the fix belongs at the stage, not the prompt.

## Degradation ladder (memorize the asymmetry)

normal → shed enhancement (rerank) → degrade (cached/lexical-only) → **fail loud**. Safety stages (access filtering, screening) are never on the ladder: they run or the request fails. Convenience degrades; safety never does.

## Failure handling rules

1. **Retries are bounded and idempotent** — retry stages that are safe to repeat, never tool calls with side effects.
2. **Fallback is a rung, not a guess** — the fallback path is designed, tested, and traced.
3. **Fail loud beats evidence-free answers** — an honest error preserves trust; a hallucinated confident answer destroys it.
4. **Every degradation is visible** — traces record which rung served the request; users may see a banner for governed domains.

## Production readiness quick bar

Golden suite green per category · degradation rungs tested (`test_pipeline_hardening.py` is the pattern) · traces sampled and human-read · rollback tested · cache keys include governance inputs · retry budgets documented. If a change can't pass that bar, it isn't done.

## The one-line diagnostic

Under load or failure, ask "which rung are we on?" — if nobody can answer from the traces, observability is the outage.
