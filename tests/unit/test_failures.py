"""Tests for the context failure laboratory (failures.py).

Every failure mode must exist, be numbered in mission order, carry real
baseline/after measurements, and — the point of a mitigation — CHANGE the
measured outcome. If a mitigation does not change its measurement, the
fixture is theater and must be redesigned.
"""

from __future__ import annotations

import unittest

from context_engineering.failures import all_failures


class FailureLaboratoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.runs = all_failures()

    def test_twelve_failures_in_mission_order(self) -> None:
        self.assertEqual(len(self.runs), 12)
        self.assertEqual(
            [r.number for r in self.runs], list(range(1, 13))
        )

    def test_every_run_is_fully_described(self) -> None:
        for run in self.runs:
            with self.subTest(failure=run.name):
                self.assertTrue(run.problem)
                self.assertTrue(run.mitigation)
                self.assertTrue(run.verdict)
                self.assertTrue(run.baseline, "empty baseline measurements")
                self.assertTrue(run.after, "empty after measurements")

    def test_every_mitigation_changes_the_measurement(self) -> None:
        for run in self.runs:
            with self.subTest(failure=run.name):
                self.assertNotEqual(
                    run.baseline, run.after,
                    f"{run.name}: mitigation did not change any measurement",
                )

    def test_overflow_reservation_mechanics(self) -> None:
        run = self.runs[0]
        self.assertEqual(run.baseline["output_reserve"], 0)
        self.assertGreater(run.after["output_reserve"], 0)
        self.assertLess(run.after["context_tokens"], run.baseline["context_tokens"])

    def test_position_moves_decisive_content_first(self) -> None:
        run = self.runs[3]
        self.assertGreater(run.baseline["decisive_position"], 0)
        self.assertEqual(run.after["decisive_position"], 0)

    def test_poisoning_is_detected_and_contained(self) -> None:
        run = self.runs[8]
        self.assertTrue(run.baseline["high_severity"])
        self.assertFalse(run.baseline["wrapped"])
        self.assertTrue(run.after["wrapped"])

    def test_citation_failure_shows_the_defect(self) -> None:
        run = self.runs[11]
        # Legacy substring check passed the fabrication...
        self.assertTrue(run.baseline["legacy_substring_check_passes"])
        # ...canonical validation does not.
        self.assertFalse(run.baseline["canonical_check_passes"])
        self.assertTrue(run.after["canonical_check_passes"])


if __name__ == "__main__":
    unittest.main()
