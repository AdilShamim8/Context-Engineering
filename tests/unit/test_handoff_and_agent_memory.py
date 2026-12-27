"""Tests for context handoffs (Workstream E) and the E7–E9 experiments."""

from __future__ import annotations

import unittest

from context_engineering.context import ComponentKind, TrustLevel
from context_engineering.handoff import ContextHandoff, Finding
from context_engineering.research.agent_memory import (
    experiment_handoff,
    experiment_memory_lifecycle,
    experiment_resume,
)
from context_engineering.research.protocol import validate_record


def sample_handoff() -> ContextHandoff:
    return ContextHandoff(
        brief="Summarize the remote-work policy.",
        findings=[Finding("Remote work allowed 2 days per week", source="hr-remote-work v2")],
        constraints=["ANSWERS MUST CITE THE POLICY VERSION."],
        open_questions=["Does the cap apply to contractors?"],
        next_step="resume at report",
    )


class HandoffTests(unittest.TestCase):
    def test_components_are_trusted_state(self) -> None:
        components = sample_handoff().to_context_components()
        self.assertTrue(components)
        for comp in components:
            self.assertEqual(comp.kind, ComponentKind.STATE)
            self.assertEqual(comp.trust, TrustLevel.TRUSTED)

    def test_constraints_render_first(self) -> None:
        components = sample_handoff().to_context_components()
        self.assertEqual(components[0].id, "handoff-constraints")

    def test_no_history_components_structurally(self) -> None:
        kinds = [c.kind for c in sample_handoff().to_context_components()]
        self.assertNotIn(ComponentKind.HISTORY, kinds)

    def test_empty_handoff_renders_empty(self) -> None:
        self.assertEqual(ContextHandoff().to_context_components(), [])

    def test_findings_carry_source_and_confidence(self) -> None:
        finding = Finding("claim", source="doc v1", confidence=0.7)
        rendered = finding.render()
        self.assertIn("source: doc v1", rendered)
        self.assertIn("0.70", rendered)

    def test_token_estimate_positive(self) -> None:
        self.assertGreater(sample_handoff().token_estimate(), 0)

    def test_from_checkpoint_defensive(self) -> None:
        class FakeCheckpoint:
            task_id = "t-9"
            outputs = {"brief": "the brief", "constraints": ["c1"]}
            remaining_stages = ["report"]

        handoff = ContextHandoff.from_checkpoint(FakeCheckpoint())
        self.assertEqual(handoff.brief, "the brief")
        self.assertEqual(handoff.constraints, ["c1"])
        self.assertIn("report", handoff.next_step)


class AgentMemoryExperimentTests(unittest.TestCase):
    def test_e7_resume_recomputes_only_interrupted_stage(self) -> None:
        record = experiment_resume()
        self.assertEqual(validate_record(record), [])
        results = record.results
        self.assertEqual(results["stages_reexecuted_on_resume"], 1)
        self.assertEqual(results["reexecuted_stages"], ["report"])
        self.assertEqual(results["stages_skipped_via_checkpoint"], 2)

    def test_e8_lifecycle_and_isolation(self) -> None:
        record = experiment_memory_lifecycle()
        self.assertEqual(validate_record(record), [])
        results = record.results
        self.assertEqual(results["hits_before_correction"], 1)
        self.assertTrue(results["correction_visible"])
        self.assertEqual(results["alice_record_leaking_into_bob"], 0)
        self.assertGreater(results["cross_scope_exposure_if_isolation_broke"], 0)
        self.assertEqual(results["hits_after_erasure"], 0)
        self.assertEqual(results["scope_erasure_count"], 1)
        self.assertEqual(results["expired_records_purged"], 1)

    def test_e9_handoff_beats_full_history(self) -> None:
        record = experiment_handoff()
        self.assertEqual(validate_record(record), [])
        results = record.results
        self.assertTrue(results["constraint_survives"])
        self.assertEqual(results["history_components_attached"], 0)
        self.assertLess(results["handoff_tokens_estimated"],
                        results["full_history_tokens_estimated"])

    def test_all_deterministic_evidence_class(self) -> None:
        for record in (experiment_resume(), experiment_memory_lifecycle(), experiment_handoff()):
            self.assertEqual(record.evidence_class, "deterministic_test")


if __name__ == "__main__":
    unittest.main()
