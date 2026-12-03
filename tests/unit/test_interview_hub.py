"""Integrity tests for the interview hub and cheatsheets (docs-as-content).

These pin the hub's contract: every file listed in the layout table exists,
every hub file is registered there, cheatsheets cover the promised topics,
and the Q&A/flashcard counts advertised in the docs match reality.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
HUB = REPO_ROOT / "interview"
CHEATSHEETS = REPO_ROOT / "cheatsheets"


class InterviewHubTests(unittest.TestCase):
    def test_layout_table_lists_every_hub_file(self) -> None:
        readme = (HUB / "README.md").read_text(encoding="utf-8")
        registered = set(re.findall(r"\[([a-z0-9-]+\.md)\]\(\1\)", readme))
        on_disk = {p.name for p in HUB.glob("*.md")} - {"README.md"}
        self.assertEqual(
            registered,
            on_disk,
            "interview/README.md layout table and disk contents diverge",
        )

    def test_hub_files_are_substantive(self) -> None:
        for path in sorted(HUB.glob("*.md")):
            words = len(path.read_text(encoding="utf-8").split())
            self.assertGreater(
                words,
                150,
                f"{path.name} is suspiciously short ({words} words)",
            )

    def test_qa_bank_advertised_count_matches(self) -> None:
        qa = (HUB / "qa-bank.md").read_text(encoding="utf-8")
        questions = re.findall(r"^### Q\d+\.", qa, flags=re.MULTILINE)
        self.assertEqual(len(questions), 42)
        self.assertIn("42 questions", (HUB / "README.md").read_text(encoding="utf-8"))

    def test_flashcard_decks_are_numbered_continuously(self) -> None:
        cards = (HUB / "flashcards.md").read_text(encoding="utf-8")
        numbers = [int(n) for n in re.findall(r"^\| (\d+) \|", cards, flags=re.MULTILINE)]
        self.assertEqual(numbers, list(range(1, 69)), "flashcard numbering broken")

    def test_question_pool_covers_sixty_questions(self) -> None:
        pool = (HUB / "question-pool.md").read_text(encoding="utf-8")
        items = re.findall(r"^\d+\. ", pool, flags=re.MULTILINE)
        self.assertEqual(len(items), 60)

    def test_mission_critical_links_resolve(self) -> None:
        # Spot-check the cross-references the hub depends on most.
        for rel in (
            "interview/README.md",
            "interview/qa-bank.md",
            "interview/system-design.md",
            "cheatsheets/README.md",
            "cheatsheets/evaluation.md",
            "glossary/glossary.md",
        ):
            self.assertTrue((REPO_ROOT / rel).exists(), f"missing {rel}")


class CheatsheetTests(unittest.TestCase):
    def test_index_lists_every_cheatsheet(self) -> None:
        index = (CHEATSHEETS / "README.md").read_text(encoding="utf-8")
        registered = set(re.findall(r"\(([a-z-]+\.md)\)", index))
        on_disk = {p.name for p in CHEATSHEETS.glob("*.md")} - {"README.md"}
        self.assertEqual(registered, on_disk)

    def test_evaluation_sheet_names_all_five_categories(self) -> None:
        sheet = (CHEATSHEETS / "evaluation.md").read_text(encoding="utf-8")
        for category in ("Ordinary", "Conflict", "No-evidence", "Authorization", "Injection"):
            self.assertIn(category, sheet)

    def test_security_sheet_states_defense_ordering(self) -> None:
        sheet = (CHEATSHEETS / "security.md").read_text(encoding="utf-8")
        self.assertIn("prevention > containment > detection > instruction", sheet.lower())


if __name__ == "__main__":
    unittest.main()
