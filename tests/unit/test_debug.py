"""Tests for context debugging views (debug.py)."""

from __future__ import annotations

import unittest

from context_engineering.budget import ContextBudget, allocate
from context_engineering.context import ComponentKind, ContextComponent
from context_engineering.debug import diff_allocations, dump_allocation, dump_component


def make_bundle() -> list:
    return [
        ContextComponent("instructions", ComponentKind.INSTRUCTION, "Answer with citations.", priority=0),
        ContextComponent("evidence", ComponentKind.EVIDENCE, "Vacation carryover cap is 5 days. " * 6, priority=1),
        ContextComponent("chatter", ComponentKind.EVIDENCE, "Lunch notes and parking. " * 12, priority=6),
    ]


class DumpTests(unittest.TestCase):
    def test_dump_renders_every_record(self) -> None:
        result = allocate(make_bundle(), ContextBudget(total_tokens=300, reserved_output_tokens=48))
        text = dump_allocation(result)
        self.assertIn("allocation:", text)
        self.assertIn("instructions", text)
        self.assertIn("evidence", text)
        self.assertIn("chatter", text)

    def test_dump_lists_tokens_and_priorities(self) -> None:
        result = allocate(make_bundle(), ContextBudget(total_tokens=300, reserved_output_tokens=48))
        text = dump_allocation(result)
        self.assertIn("tok", text)
        self.assertIn("priority=", text)

    def test_dump_component_shows_metadata(self) -> None:
        comp = ContextComponent(
            "evidence", ComponentKind.EVIDENCE, "text",
            relevance=0.9, selection_reason="top relevance",
        )
        text = dump_component(comp)
        self.assertIn("evidence [evidence/neutral]", text)
        self.assertIn("relevance=0.9", text)
        self.assertIn("selection_reason=top relevance", text)


class DiffTests(unittest.TestCase):
    def _alloc(self, total: int):
        return allocate(make_bundle(), ContextBudget(total_tokens=total, reserved_output_tokens=48))

    def test_identical_allocations_have_empty_diff(self) -> None:
        diff = diff_allocations(self._alloc(300), self._alloc(300))
        self.assertTrue(diff.empty)
        self.assertIn("no differences", diff.summary())

    def test_tighter_budget_shows_shrinks_and_removals(self) -> None:
        loose, tight = self._alloc(300), self._alloc(200)
        diff = diff_allocations(loose, tight)
        self.assertFalse(diff.empty)
        self.assertTrue(
            diff.removed or diff.shrunk or diff.fate_changes,
            "tighter budget must visibly lose something",
        )

    def test_fate_change_detected(self) -> None:
        loose, tight = self._alloc(300), self._alloc(200)
        diff = diff_allocations(loose, tight)
        fates = {cid for cid, _, _ in diff.fate_changes}
        removed = {cid for cid, _, _ in diff.removed}
        self.assertTrue(fates or removed, "chatter must be dropped or truncated under the tight budget")

    def test_summary_is_readable(self) -> None:
        diff = diff_allocations(self._alloc(300), self._alloc(200))
        summary = diff.summary()
        self.assertTrue(any(marker in summary for marker in ("+", "-", "~", "!")))


if __name__ == "__main__":
    unittest.main()
