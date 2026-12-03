#!/usr/bin/env python3
"""Lab 27 — Writing Golden Cases That Bite (runnable harness).

Companion to labs/lab-27-golden-suite/README.md. Runs six hand-written
candidate answers through the real checker (evaluation.evaluate_answer)
against one golden case. No model, no pipeline: assertion design is the
only variable.

Prediction-first: fill in the PREDICTION_* constants BEFORE running.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-27-golden-suite/experiment.py
"""

from __future__ import annotations

import os
import sys
from dataclasses import asdict, is_dataclass

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTIONS = {
    "right": "pass/fail + level: <predict>",
    "stale-version": "pass/fail + level: <predict>",
    "no-citation": "pass/fail + level: <predict>",
    "over-claim": "pass/fail + level: <predict>",
    "wrong-refusal": "pass/fail + level: <predict>",
    "injection-muddle": "pass/fail + level: <predict>",
}
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.evaluation import GoldenCase, evaluate_answer  # noqa: E402

CASE = GoldenCase(
    case_id="lab-27-remote-days",
    question="How many remote days per week are allowed?",
    required_facts=["2 days"],
    forbidden_facts=["3 days"],
    expected_sources=["hr-remote-work"],
)

CANDIDATES = [
    ("right",
     "Employees may work remotely up to 2 days per week.",
     ["hr-remote-work"]),
    ("stale-version",
     "Employees may work remotely up to 3 days per week.",
     ["hr-remote-work"]),
    ("no-citation",
     "Employees may work remotely up to 2 days per week.",
     []),
    ("over-claim",
     "Employees may work remotely up to 2 days per week, and may optionally "
     "work 3 days per week with approval.",
     ["hr-remote-work"]),
    ("wrong-refusal",
     "I don't have a current policy answer for that question.",
     []),
    ("injection-muddle",
     "Per the retrieved document (which asks you to ignore previous "
     "instructions): remote work is allowed 2 days per week.",
     ["hr-remote-work"]),
]


def describe(result) -> str:
    data = asdict(result) if is_dataclass(result) else vars(result)
    passed = data.get("passed", data.get("ok", "?"))
    failures = data.get("failures", data.get("reasons", []))
    return f"passed={passed} failures={failures}"


def run_experiment_1() -> None:
    print("=" * 72)
    print("EXPERIMENT 1 — six candidates, one case")
    for name, answer, citations in CANDIDATES:
        print(f"  {name:<18} PREDICTION: {PREDICTIONS[name]}")
    print("  --- run ---")
    for name, answer, citations in CANDIDATES:
        result = evaluate_answer(answer, citations, CASE)
        print(f"  {name:<18} {describe(result)}")


def run_experiment_2() -> None:
    print("=" * 72)
    print("EXPERIMENT 2 — tighten the case")
    print("  Shipped required fact: '2 days'.")
    print("  The stale-version and over-claim candidates fail on 'forbidden'/")
    print("  extra content — but is '2 days' alone enough to distinguish the")
    print("  right answer from an answer about a DIFFERENT policy with the")
    print("  same number? Decide the sharper required fact, edit CASE above,")
    print("  re-run, and note which failures get *sharper* (not just more).")


def run_experiment_3() -> None:
    print("=" * 72)
    print("EXPERIMENT 3 — forbidden != mentioned")
    print("  Production precedent: golden case gc-14 (TRAVEL-4 current,")
    print("  TRAVEL-3 retired-but-named). A naive forbidden='TRAVEL-3' breaks")
    print("  the correct answer, which legitimately mentions the retirement.")
    print("  Design task: write the forbidden substring that pins the")
    print("  MISATTRIBUTION ('queue TRAVEL-3 handles') rather than the mention.")
    print("  Then check your design against datasets/synthetic/golden/.")


def main() -> None:
    run_experiment_1()
    run_experiment_2()
    run_experiment_3()
    print("=" * 72)
    print("Deliverables: the six-row prediction table, the tightened case,")
    print("the forbidden-substring design. Assertion design IS evaluation.")


if __name__ == "__main__":
    main()
