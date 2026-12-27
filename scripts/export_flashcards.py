#!/usr/bin/env python3
"""Export the interview flashcards to a spaced-repetition CSV.

Parses ``interview/flashcards.md`` (tables with ``| # | Prompt | Answer |``)
and writes ``interview/spaced-repetition.csv`` with columns
``deck,prompt,answer`` — importable into Anki (comma-separated, UTF-8,
quoted fields) so the last-48-hours deck becomes an actual spaced
repetition schedule instead of a reading exercise.

Usage: python scripts/export_flashcards.py
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "interview" / "flashcards.md"
TARGET = ROOT / "interview" / "spaced-repetition.csv"

DECK_RE = re.compile(r"^##\s+(?:Deck\s+)?([A-Z0-9][^——]*)[—–-]+\s*(.+)$")


def parse_decks(text: str):
    """Yield (deck, prompt, answer) from the markdown tables."""
    deck = "unassigned"
    for line in text.splitlines():
        header = DECK_RE.match(line.strip())
        if header:
            deck = header.group(1).strip()
            continue
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 3 or not cells[0].isdigit():
            continue  # header rows, separators, notes
        _, prompt, answer = cells
        if prompt.lower() == "prompt":
            continue
        yield deck, prompt, answer


def main() -> int:
    rows = list(parse_decks(SOURCE.read_text(encoding="utf-8")))
    if not rows:
        print("no flashcards found — refusing to write an empty export", file=sys.stderr)
        return 2
    with TARGET.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, quoting=csv.QUOTE_ALL)
        writer.writerow(["deck", "prompt", "answer"])
        for row in rows:
            writer.writerow(row)
    print(f"exported {len(rows)} cards across {len({r[0] for r in rows})} decks → {TARGET.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
