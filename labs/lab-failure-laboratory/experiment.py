#!/usr/bin/env python3
"""Lab — The Context Failure Laboratory (runnable harness).

Runs all twelve failure modes from src/context_engineering/failures.py:
problem, baseline behavior, mitigation, after, verdict, limitations.
Prediction-first: write down which mitigations you expect to COST
something (they all do — name the trade) before running.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-failure-laboratory/experiment.py
    # or: PYTHONPATH=src python -m context_engineering.cli labs lab-failure-laboratory
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTION = "the costliest mitigation trade will be: <predict>"
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.failures import all_failures  # noqa: E402


def main() -> None:
    print(f"PREDICTION: {PREDICTION}")
    print("=" * 74)
    for run in all_failures():
        print(f"[{run.number:>2}] {run.name.upper()}")
        print(f"     problem:    {run.problem}")
        print(f"     baseline:   {run.baseline}")
        print(f"     mitigation:{run.mitigation}")
        print(f"     after:      {run.after}")
        print(f"     verdict:    {run.verdict}")
        print(f"     limits:     {run.limitations}")
        print("-" * 74)
    print("All twelve are STRUCTURAL simulations: they demonstrate failure")
    print("mechanics and mitigation effects on measurable structure — token")
    print("counts, positions, flags, decisions. They do not measure model")
    print("quality; that requires the optional model runner + Ch. 27 discipline.")
    print("Deliverable: for three failures, write the cost the mitigation")
    print("traded away in one sentence each. If you can't name the cost,")
    print("you haven't understood the mitigation.")


if __name__ == "__main__":
    main()
