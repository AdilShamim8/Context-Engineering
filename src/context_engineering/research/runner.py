"""Research-suite runner: execute, validate, and persist experiment records.

Usage:
    PYTHONPATH=src python -m context_engineering.research.runner
    PYTHONPATH=src python -m context_engineering.research.runner --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .agent_memory import run_agent_memory_experiments
from .experiments import run_all_experiments
from .protocol import validate_record

DEFAULT_RESULTS = Path(__file__).resolve().parents[3] / "docs" / "research" / "results.json"


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON only")
    parser.add_argument("--out", default=str(DEFAULT_RESULTS), help="results JSON path")
    args = parser.parse_args(argv)

    records = run_all_experiments() + run_agent_memory_experiments()
    problems: dict = {}
    for record in records:
        issues = validate_record(record)
        if issues:
            problems[record.experiment_id] = issues
    if problems:
        print(f"PROTOCOL VIOLATIONS: {json.dumps(problems, indent=2)}", file=sys.stderr)
        return 2

    payload = {
        "suite": "context-rot-and-agent-memory-research",
        "protocol": "records validated by research.protocol.validate_record",
        "evidence_classes_present": sorted({r.evidence_class for r in records}),
        "experiments": [r.to_dict() for r in records],
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print("context-rot research suite — all records protocol-valid")
    print("=" * 74)
    for r in records:
        print(f"[{r.experiment_id}] ({r.evidence_class})")
        print(f"  question:    {r.research_question}")
        print(f"  hypothesis:  {r.hypothesis[:90]}…")
        print(f"  baseline:    {r.baseline}")
        print(f"  sample:      {r.sample_size} | seed: {r.seed}")
        print(f"  limitations: {r.limitations[:90]}…")
        print("-" * 74)
    print(f"results written: {out}")
    print("Evidence discipline: synthetic simulations demonstrate the protocol,")
    print("not real-model behavior; deterministic mechanics are exact.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
