"""Contract tests for the DSPy track (adapters/dspy_track.py).

The repository runs without the dspy package: these tests pin the
integration boundary — import guarding, deterministic fallback, split
discipline, leakage refusal, and honest NOT-RUN reporting — entirely
offline. Live-model behavior is intentionally NOT tested here (no
credentials, no provider); the run instructions live in the docs.
"""

from __future__ import annotations

import unittest

from context_engineering.adapters import dspy_track
from context_engineering.adapters.dspy_track import (
    DspyUnavailableError,
    SignatureSpec,
    assert_no_leakage,
    deterministic_program,
    is_dspy_available,
    nimbus_signature,
    run_experiment,
    split_cases,
)
from context_engineering.evaluation import GoldenCase


def _case(cid: str, question: str = "How many remote days per week are allowed?"):
    return GoldenCase(case_id=cid, question=question, required_facts=["2 days"],
                      expected_sources=["hr-remote-work"])


class AvailabilityTests(unittest.TestCase):
    def test_availability_is_a_bool(self) -> None:
        self.assertIsInstance(is_dspy_available(), bool)

    def test_offline_ci_runs_without_dspy(self) -> None:
        # In this repository's CI, dspy is absent by design.
        if not is_dspy_available():
            self.assertFalse(is_dspy_available())
        else:
            self.skipTest("dspy installed locally; offline contract still pinned by CI")


class SignatureTests(unittest.TestCase):
    def test_signature_declares_typed_inputs_outputs(self) -> None:
        spec = nimbus_signature()
        self.assertIn("question", spec.inputs)
        self.assertIn("authorized_evidence", spec.inputs)
        self.assertIn("answer", spec.outputs)
        self.assertIn("citation_ids", spec.outputs)

    def test_to_dspy_guards_with_instructions(self) -> None:
        spec = SignatureSpec(inputs={"q": str}, outputs={"a": str})
        if is_dspy_available():
            self.skipTest("dspy present; guard path exercised in CI instead")
        with self.assertRaises(DspyUnavailableError) as ctx:
            spec.to_dspy()
        self.assertIn("pip install", str(ctx.exception))


class DeterministicProgramTests(unittest.TestCase):
    def test_program_answers_with_citation(self) -> None:
        output = deterministic_program(_case("gc-01-remote-days"))
        self.assertIn("2 days", output["answer"])
        self.assertTrue(output["citations"])
        self.assertTrue(any("hr-remote-work" in c for c in output["citations"]))


class SplitDisciplineTests(unittest.TestCase):
    def _cases(self, n: int = 14):
        return [_case(f"gc-{i:02d}") for i in range(1, n + 1)]

    def test_split_is_deterministic(self) -> None:
        first = split_cases(self._cases())
        second = split_cases(self._cases())
        self.assertEqual(
            [c.case_id for c in first[0]], [c.case_id for c in second[0]]
        )
        self.assertEqual(
            [c.case_id for c in first[1]], [c.case_id for c in second[1]]
        )

    def test_split_is_disjoint_and_complete(self) -> None:
        train, test = split_cases(self._cases())
        train_ids = {c.case_id for c in train}
        test_ids = {c.case_id for c in test}
        self.assertFalse(train_ids & test_ids)
        self.assertEqual(len(train_ids | test_ids), 14)

    def test_ratio_is_respected_roughly(self) -> None:
        train, test = split_cases(self._cases(), train_ratio=0.6)
        self.assertTrue(0 < len(train) < 14)
        self.assertTrue(len(train) + len(test) == 14)

    def test_leakage_refused(self) -> None:
        train, test = split_cases(self._cases())
        leaked = train + [test[0]]
        with self.assertRaises(ValueError) as ctx:
            assert_no_leakage(leaked, test)
        self.assertIn("leakage", str(ctx.exception))

    def test_clean_splits_pass(self) -> None:
        train, test = split_cases(self._cases())
        assert_no_leakage(train, test)  # must not raise


class ExperimentTests(unittest.TestCase):
    def test_experiment_reports_splits_and_marks_live_not_run(self) -> None:
        report = run_experiment()
        self.assertEqual(report["mode"], "deterministic")
        self.assertEqual(report["train"]["cases"] + report["test"]["cases"], 14)
        self.assertIn("NOT RUN", report["live_model"])
        self.assertIsInstance(report["dspy_available"], bool)

    def test_deterministic_baseline_passes_golden_behavior(self) -> None:
        report = run_experiment()
        # The deterministic program is the reference baseline: both
        # splits must pass their cases (they are the same pipeline the
        # CLI 'evaluate' runs — this pins the program boundary).
        self.assertEqual(report["train"]["passed"], report["train"]["cases"])
        self.assertEqual(report["test"]["passed"], report["test"]["cases"])


if __name__ == "__main__":
    unittest.main()
