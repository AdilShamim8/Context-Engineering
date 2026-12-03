#!/usr/bin/env python3
"""Check every internal Markdown link in the repository resolves to a real path.

Relative links are resolved against the directory of the file that contains
them (Markdown semantics). Anchor-only links and external URLs are skipped.
Exit code 1 if any broken link is found; a per-file report is printed either
way so the script can run in CI.

Usage:
    python scripts/check_links.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    broken: list[tuple[Path, str, str]] = []
    checked = 0
    for md in sorted(ROOT.rglob("*.md")):
        if any(part in {"node_modules", ".git", "__pycache__"} for part in md.parts):
            continue
        text = md.read_text(encoding="utf-8")
        # Strip fenced code blocks so links inside examples are not checked.
        for line_block in re.split(r"```.*?```", text, flags=re.DOTALL)[::2]:
            pass
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            checked += 1
            path_part = target.split("#")[0]
            if not path_part:
                continue
            resolved = (md.parent / path_part).resolve()
            if not resolved.exists():
                broken.append((md.relative_to(ROOT), target, str(resolved)))
    print(f"Checked {checked} internal links across the repository.")
    if broken:
        print(f"\nBROKEN LINKS ({len(broken)}):")
        for file, target, resolved in broken:
            print(f"  {file} -> {target} (resolved: {resolved})")
        return 1
    print("All internal links resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
