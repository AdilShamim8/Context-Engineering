"""Tests for the context-rot research suite (Workstream D).

Two layers: the PROTOCOL (records must be complete and correctly
evidence-classed) and the EXPERIMENTS (deterministic, reproducible,
honest about what is measured vs. simulated).
"""

from __future__ import annotations

import json
import unittest

from context_engineering.research import (
    EvidenceClass,
    ExperimentRecord,
    run_all_experiments,
    synthetic_attention_weight,
    validate_record,
)


def valid_record() -> ExperimentRecord:
    return ExperimentRecord(
        experiment_id="E-test",
        research_question="Does the discipline hold?",
        hypothesis="Records without provenance are rejected.",
        dataset_version="synthetic-fixtures-v1",
        model_version="deterministic mechanics v1",
        baseline="none",
        sample_size=10,
        metrics={"m": "v"},
        results={"r": 1},
        limitations="always present",
        reproduction="python -m context_engineering.research.runner",
    )


class ProtocolTests(unittest.TestCase):
    def test_complete_record_validates(self) -> None:
        self.assertEqual(validate_record(valid_record()), [])

    def test_incomplete_records_rejected(self) -> None:
        for missing in ("hypothesis", "limitations", "reproduction", "baseline",
                        "sample_size", "metrics", "results"):
            record = valid_record()
            if missing == "sample_size":
                record.sample_size = 0
            elif missing in ("metrics", "results"):
                setattr(record, missing, {})
            else:
                setattr(record, missing, "")
            problems = validate_record(record)
            self.assertTrue(problems, f"missing {missing} should be rejected")
            self.assertIn(missing, " ".join(problems))

    def test_unknown_evidence_class_rejected(self) -> None:
        record = valid_record()
        record.evidence_class = "vibes"
        self.assertTrue(validate_record(record))

    def test_synthetic_class_requires_not_fit_label(self) -> None:
        record = valid_record()
        record.evidence_class = EvidenceClass.SYNTHETIC_SIMULATION.value
        record.model_version = "some model"
        problems = validate_record(record)
        self.assertTrue(any("illustrative" in p or "NOT fit" in p for p in problems))
        record.model_version = "synthetic-attention-profile v1 (U-shape, floor 0.55, illustrative — NOT fit to any real model)"
        self.assertEqual(validate_record(record), [])


class AttentionProfileTests(unittest.TestCase):
    def test_u_shape_ends_beat_middle(self) -> None:
        middle = synthetic_attention_weight(5, 11)
        self.assertGreater(synthetic_attention_weight(0, 11), middle)
        self.assertGreater(synthetic_attention_weight(10, 11), middle)

    def test_floor_at_middle(self) -> None:
        self.assertAlmostEqual(synthetic_attention_weight(5, 11), 0.55, places=6)

    def test_singleton_full_attention(self) -> None:
        self.assertEqual(synthetic_attention_weight(0, 1), 1.0)


class ExperimentSuiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.records = {r.experiment_id: r for r in run_all_experiments()}

    def test_six_experiments_all_protocol_valid(self) -> None:
        self.assertEqual(len(self.records), 6)
        for record in self.records.values():
            self.assertEqual(validate_record(record), [], record.experiment_id)

    def test_expected_experiment_ids(self) -> None:
        self.assertEqual(
            sorted(self.records),
            ["E1-placement", "E2-length", "E3-noise", "E4-compression",
             "E5-selection", "E6-longhorizon"],
        )

    def test_results_are_deterministic(self) -> None:
        first = run_all_experiments()
        second = run_all_experiments()
        self.assertEqual(
            [json.dumps(r.to_dict(), sort_keys=True) for r in first],
            [json.dumps(r.to_dict(), sort_keys=True) for r in second],
        )

    def test_e1_u_shape_confirmed(self) -> None:
        record = self.records["E1-placement"]
        self.assertTrue(record.results["u_shape_confirmed_under_simulation"])

    def test_e2_documents_the_simulation_boundary(self) -> None:
        results = self.records["E2-length"].results
        self.assertTrue(results["weak_count_grows"])
        self.assertTrue(results["fixed_position_does_not_decline"])
        self.assertFalse(results["can_establish_length_rot"])

    def test_e3_conflict_risk_flagged(self) -> None:
        self.assertTrue(self.records["E3-noise"].results["conflict_risk_not_captured_by_attention"])

    def test_e4_strategies_and_not_run_marker(self) -> None:
        strategies = self.records["E4-compression"].results["strategies"]
        self.assertEqual(strategies["model-based-compaction"]["status"],
                         "NOT RUN — requires live provider (opt-in)")
        self.assertLess(strategies["structured-summary"]["tokens"], strategies["none"]["tokens"])
        self.assertGreaterEqual(strategies["extractive"]["facts_retained"],
                                strategies["truncation"]["facts_retained"])

    def test_e5_order_decides_survival(self) -> None:
        strategies = self.records["E5-selection"].results["strategies"]
        self.assertFalse(strategies["recency"]["decisive_retained"])
        self.assertFalse(strategies["budget-aware-default"]["decisive_retained"])
        self.assertTrue(strategies["relevance"]["decisive_retained"])
        self.assertTrue(strategies["budget-aware-prioritized"]["decisive_retained"])

    def test_e6_window_loses_constraint_notes_keep_it(self) -> None:
        policies = self.records["E6-longhorizon"].results["policies"]
        self.assertFalse(policies["sliding-window"]["constraint_survives"])
        self.assertTrue(policies["window+notes"]["constraint_survives"])
        self.assertTrue(policies["compaction"]["constraint_survives"])
        self.assertLess(policies["compaction"]["components"],
                        policies["full-history"]["components"])

    def test_evidence_class_discipline(self) -> None:
        synthetic = {"E1-placement", "E2-length", "E3-noise"}
        for experiment_id, record in self.records.items():
            expected = (
                EvidenceClass.SYNTHETIC_SIMULATION.value if experiment_id in synthetic
                else EvidenceClass.DETERMINISTIC_TEST.value
            )
            self.assertEqual(record.evidence_class, expected, experiment_id)


if __name__ == "__main__":
    unittest.main()
