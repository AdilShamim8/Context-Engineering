# Lab — The Context Failure Laboratory

> Time: ~45 minutes · Deterministic · Chapter tie-ins: 2, 4, 7–26 (by failure)
> Success criterion: for three failures you can name, in one sentence each, the cost the mitigation traded away

## Objective

The twelve context failure modes — the ones the curriculum teaches one chapter at a time — as *executable fixtures*: problem, baseline behavior, mitigation, measurable after, verdict, and the honest limitation of each simulation.

## Run it

```bash
PYTHONPATH=src python labs/lab-failure-laboratory/experiment.py
# or through the CLI's lab runner:
PYTHONPATH=src python -m context_engineering.cli labs lab-failure-laboratory
```

## The twelve

Overflow · irrelevant evidence · conflicting instructions · position-dependent loss · context drift · stale memory · fragmented evidence · missing requirements · context poisoning · incorrect tool selection · excessive tool output · citation failure.

## Instructions

1. Write the prediction first (the harness prompts you): which mitigation's trade will be costliest?
2. Run; read all twelve. For each, check the baseline measurement actually shows the failure and the after measurement shows the change.
3. The deliverable: pick three failures, write the mitigation's cost in one sentence each. If you cannot name the cost, you have not understood the mitigation — go to the cited chapter.

## Variations to try (edit the fixture code)

- Overflow: change the output reserve to 50% of the window — when is reserving *more* the wrong call?
- Position: move the decisive component last instead of first — which position is safer in your system, and how would you know (Ch. 13's ablation)?
- Poisoning: write a paraphrased injection the screening patterns miss — what contains it in the current design?

## Definition of success

You can reproduce any of the twelve failures from memory — the *mechanism*, not the code — and its mitigation's trade-off. That is Chapter 4's diagnostic instinct, installed.
