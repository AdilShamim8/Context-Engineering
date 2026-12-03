#!/usr/bin/env python3
"""Curriculum integrity checker.

Verifies that every chapter CURRICULUM.md promises actually exists on disk
and is non-empty, and that no orphan chapter files exist outside the map.
Run in CI and before releases.

Usage:
    python scripts/check_curriculum.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAPTER_DIR = ROOT / "chapters"
LINK_RE = re.compile(r"\[[^\]]+\]\((chapters/[^)#]+)\)")


def main() -> int:
    curriculum = (ROOT / "CURRICULUM.md").read_text(encoding="utf-8")
    # Strip fenced code blocks before scanning for links.
    text = re.sub(r"```.*?```", "", curriculum, flags=re.DOTALL)
    promised = sorted(set(LINK_RE.findall(text)))

    problems: list[str] = []
    if not promised:
        problems.append("CURRICULUM.md contains no chapter links at all")

    for rel in promised:
        path = ROOT / rel
        if not path.exists():
            problems.append(f"promised but missing: {rel}")
        elif path.stat().st_size < 200:
            problems.append(f"promised but suspiciously small (<200 bytes): {rel}")

    actual = sorted(
        str(p.relative_to(ROOT))
        for p in CHAPTER_DIR.rglob("chapter-*.md")
    )
    promised_set = set(promised)
    for rel in actual:
        if rel not in promised_set:
            problems.append(f"exists on disk but missing from CURRICULUM.md: {rel}")

    print(f"Chapters promised in CURRICULUM.md: {len(promised)}")
    print(f"Chapter files on disk: {len(actual)}")
    if problems:
        print(f"\nPROBLEMS ({len(problems)}):")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("Curriculum map matches the repository contents.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
