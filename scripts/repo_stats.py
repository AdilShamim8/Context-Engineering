#!/usr/bin/env python3
"""Authoritative repository statistics, generated from the source tree.

The mission requires statistics derived from verified artifacts, not from
README claims (which have historically drifted). This script walks the
actual tree and prints a Markdown table plus a JSON object; the JSON is
the machine-readable source of record for README/CURRICULUM sync.

Usage:
    python scripts/repo_stats.py            # markdown + json to stdout
    python scripts/repo_stats.py --json     # json only
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def count_files(pattern: str, root: Path = ROOT) -> int:
    return len(list(root.glob(pattern)))


def count_rglob(pattern: str, root: Path = ROOT) -> int:
    return len([p for p in root.rglob(pattern) if ".git" not in p.parts])


def chapter_count() -> int:
    return count_rglob("chapters/**/chapter-*.md")


def part_count() -> int:
    return len([p for p in (ROOT / "chapters").iterdir() if p.is_dir()])


def lab_count() -> int:
    return len([p for p in (ROOT / "labs").iterdir() if p.is_dir()])


def runnable_lab_count() -> int:
    return len([p for p in (ROOT / "labs").glob("*/experiment.py")])


def project_spec_count() -> int:
    # spec files live at projects/<tier>/<name>/README.md (excludes the index)
    return len([p for p in (ROOT / "projects").glob("*/*/README.md")])


def interview_count() -> int:
    return len(list((ROOT / "interview").glob("*.md")))


def cheatsheet_count() -> int:
    sheets = [p for p in (ROOT / "cheatsheets").glob("*.md") if p.name != "README.md"]
    return len(sheets)


def library_module_count() -> int:
    pkg = ROOT / "src" / "context_engineering"
    return len(list(pkg.glob("*.py"))) + len(list(pkg.glob("adapters/*.py")))


def skill_count() -> int:
    return len(list((ROOT / "skills").glob("*/SKILL.md")))


def test_file_count() -> int:
    return len([p for p in (ROOT / "tests").rglob("test_*.py")])


def test_case_count() -> int:
    """Static count of test methods (unittest/pytest style)."""
    total = 0
    for path in (ROOT / "tests").rglob("test_*.py"):
        text = path.read_text(encoding="utf-8")
        total += len(re.findall(r"^\s+def test_", text, flags=re.M))
    return total


def golden_case_count() -> int:
    path = ROOT / "datasets" / "synthetic" / "golden" / "golden_cases.json"
    if not path.exists():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    return len(data.get("cases", []))


def website_page_count() -> int:
    return len(list((ROOT / "docs" / "website").glob("*.html")))


def collect() -> dict:
    return {
        "chapters": chapter_count(),
        "curriculum_parts": part_count(),
        "labs_total": lab_count(),
        "labs_runnable": runnable_lab_count(),
        "project_specs": project_spec_count(),
        "interview_files": interview_count(),
        "cheatsheets": cheatsheet_count(),
        "library_modules": library_module_count(),
        "skills": skill_count(),
        "test_files": test_file_count(),
        "test_cases": test_case_count(),
        "golden_cases": golden_case_count(),
        "website_pages": website_page_count(),
        "generated_from": str(ROOT.name),
    }


LABELS = {
    "chapters": "Chapters (chapters/**/chapter-*.md)",
    "curriculum_parts": "Curriculum parts (chapters/ subdirs)",
    "labs_total": "Lab directories",
    "labs_runnable": "Runnable labs (experiment.py)",
    "project_specs": "Project specs (projects/*/*/README.md)",
    "interview_files": "Interview files",
    "cheatsheets": "Cheatsheets (excl. index)",
    "library_modules": "Library modules (src/, incl. adapters)",
    "skills": "Agent Skills (skills/*/SKILL.md)",
    "test_files": "Test files",
    "test_cases": "Test cases (static method count)",
    "golden_cases": "Golden cases",
    "website_pages": "Website pages (docs/website/*.html)",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON only")
    args = parser.parse_args()

    stats = collect()
    if args.json:
        print(json.dumps(stats, indent=2, sort_keys=True))
        return 0

    print("| Metric | Count (source-derived) |")
    print("|---|---|")
    for key, count in stats.items():
        if key == "generated_from":
            continue
        print(f"| {LABELS[key]} | {count} |")
    print()
    print("```json")
    print(json.dumps(stats, indent=2, sort_keys=True))
    print("```")
    return 0


if __name__ == "__main__":
    sys.exit(main())
