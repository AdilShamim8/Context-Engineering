"""Tests for the DSPy-style context selection program (Workstream C)."""

from __future__ import annotations

import unittest

from context_engineering.adapters.dspy_selection import (
    SelectionCandidate,
    deterministic_selection_program,
    selection_signature,
)


def candidates():
    return [
        SelectionCandidate("instructions", 10, priority=0, required=True),
        SelectionCandidate("evidence-a", 30, priority=1),
        SelectionCandidate("evidence-b", 40, priority=2),
        SelectionCandidate("chatter", 50, priority=8),
    ]


class SignatureTests(unittest.TestCase):
    def test_signature_declared_as_data(self) -> None:
        spec = selection_signature()
        self.assertIn("candidates", spec.inputs)
        self.assertIn("budget_tokens", spec.inputs)
        self.assertIn("selected_ids", spec.outputs)
        self.assertIn("rationale", spec.outputs)


class SelectionProgramTests(unittest.TestCase):
    def test_required_always_included(self) -> None:
        result = deterministic_selection_program(candidates(), budget_tokens=10)
        self.assertIn("instructions", result["selected_ids"])
        self.assertTrue(result["rationale"])

    def test_generous_budget_includes_everything(self) -> None:
        result = deterministic_selection_program(candidates(), budget_tokens=200)
        self.assertEqual(len(result["selected_ids"]), 4)
        self.assertEqual(result["tokens_remaining"], 200 - 130)

    def test_tight_budget_drops_low_priority_first(self) -> None:
        result = deterministic_selection_program(candidates(), budget_tokens=45)
        # instructions(10) + evidence-a(30) = 40 fit; chatter (priority 8) drops.
        self.assertIn("instructions", result["selected_ids"])
        self.assertIn("evidence-a", result["selected_ids"])
        self.assertNotIn("chatter", result["selected_ids"])
        self.assertTrue(
            any("chatter" in line and "dropped" in line for line in result["rationale"].splitlines())
        )

    def test_priority_beats_size(self) -> None:
        # evidence-b is bigger but higher priority (2 < 3): with room for
        # one of the two, priority wins.
        cands = [
            SelectionCandidate("small-low-priority", 10, priority=6),
            SelectionCandidate("big-high-priority", 10, priority=1),
        ]
        result = deterministic_selection_program(cands, budget_tokens=10)
        self.assertEqual(result["selected_ids"], ["big-high-priority"])

    def test_required_overrun_is_flagged_not_hidden(self) -> None:
        cands = [SelectionCandidate("huge-instructions", 100, priority=0, required=True)]
        result = deterministic_selection_program(cands, budget_tokens=10)
        self.assertIn("huge-instructions", result["selected_ids"])
        self.assertTrue(any("WARNING" in line for line in result["rationale"].splitlines()))

    def test_negative_budget_rejected(self) -> None:
        with self.assertRaises(ValueError):
            deterministic_selection_program(candidates(), budget_tokens=-1)

    def test_empty_candidates(self) -> None:
        result = deterministic_selection_program([], budget_tokens=100)
        self.assertEqual(result["selected_ids"], [])
        self.assertEqual(result["tokens_remaining"], 100)

    def test_zero_budget_keeps_only_required(self) -> None:
        result = deterministic_selection_program(candidates(), budget_tokens=0)
        self.assertEqual(result["selected_ids"], ["instructions"])


if __name__ == "__main__":
    unittest.main()
