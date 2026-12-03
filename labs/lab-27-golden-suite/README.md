# Lab 27 — Writing Golden Cases That Bite

> Time: ~40 minutes · Deterministic · Chapter tie-ins: 27, 28
> Success criterion: you can predict, before running the checker, exactly which assertion fails and at which level

## Objective

Most evaluation suites are coverage theater: cases that assert what the system already does. This lab teaches the craft of cases that *bite* — specific, behavioral, category-covering — by writing assertions against hand-written answers (no model, no pipeline) so the only variable is **assertion design**.

## Setup

```bash
PYTHONPATH=src python labs/lab-27-golden-suite/experiment.py
```

The harness defines six candidate answers to one question (a policy answer done right, a stale version, a missing citation, a refusal that should not refuse, an over-claim, and an injection-adjacent muddle) and runs each against a golden case through the real checker (`evaluation.evaluate_answer`). Your job is to predict pass/fail *and the failure level* before looking.

## Experiments

**Experiment 1 — the six answers.** For each candidate: predicted verdict, predicted failure level (missing fact / missing source / forbidden content / wrong-refusal), then run and reconcile. Any miss in your prediction is the lab working — assertion semantics are the skill.

**Experiment 2 — tighten the case.** The shipped case has one weak assertion (a required fact that several wrong answers satisfy). Find it, decide what the *right* required fact is, edit the case in the harness, and re-run: the right answer passes, the wrong ones still fail, but for sharper reasons. Write the one sentence: what made your assertion better?

**Experiment 3 — forbidden ≠ mentioned.** Add a forbidden fact that the *correct* answer legitimately mentions (see golden case gc-14 for the production precedent). Show how a naive forbidden check breaks a correct answer, and design the forbidden substring that pins the misattribution instead. This is the repo's hardest-won assertion lesson.

## Deliverables

The six-row prediction table, the tightened case diff, and the forbidden-substring design from Experiment 3.

## Definition of success

You can state the checker's failure levels from memory and design a case where each level fires deliberately — and you have one sentence on why string-equality assertions on model output are banned (they test the model's wording, not the system's behavior; Ch. 27's assertion rules).
