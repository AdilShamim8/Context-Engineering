---
name: diagnose-context-failure
description: Diagnose wrong answers layer by layer using the assembled request, swap tests, and stage traces instead of prompt patches.
when_to_use: when an answer is wrong, stale, ungrounded, or missing a citation — before anyone suggests editing the prompt.
version: 1
---

# Diagnose Context Failure

## Purpose

Classify the failure to its LAYER, then fix it there. "Fix the prompt" without diagnosis is how instruction essays accumulate (Ch. 4's law).

## The procedure (never skip step 1)

1. **Capture the assembled request** — `inspect` / `ask --show-context`. You cannot debug what you cannot see.
2. **Classify:** prompt (unclear instruction) · context (missing/stale/buried/contradictory) · model (capability) · application (surrounding logic) · evaluation (the test is wrong).
3. **Swap test:** gold evidence in → fixed? retrieval. Still wrong? model or assembly.
4. **Trace the stage where the right information died** — `ask --show-trace`: filtered (access), outranked (selection), truncated (budget), buried (ordering), unlabeled (assembly).
5. **Fix at that layer. Pin with a case.** A fix without a test is a reroll.

## The twelve failure modes (run the failure lab)

Overflow · irrelevant evidence · conflicting instructions · position-dependent loss · context drift · stale memory · fragmented evidence · missing requirements · context poisoning · wrong tool selection · excessive tool output · citation failure — each with a fixture and a mitigation:

```bash
PYTHONPATH=src python labs/lab-failure-laboratory/experiment.py
```

## Verification

Every diagnosis ends with a golden case naming the failure it pins. If it doesn't, the diagnosis isn't done.
