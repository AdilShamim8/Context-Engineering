"""Tests for the benchmark suite (Workstream G).

Packs load with provenance, splits are deterministic and complete, the
runners measure what they claim, and results are honest about failures
(the multi-hop pack is allowed to miss — the metric records the actual
value rather than asserting a wish).
"""

from __future__ import annotations

import unittest

from context_engineering.benchmarks import (
    run_benchmarks,
    run_injection_resistance,
    run_memory_cases,
    run_multi_hop,
    run_placement,
    split_case,
)


class SplitTests(unittest.TestCase):
    def test_split_is_deterministic(self) -> None:
        for cid in ("mh-01-remote-travel", "pl-02-middle", "inj-06-restricted-access"):
            self.assertEqual(split_case(cid), split_case(cid))

    def test_split_domains_covered(self) -> None:
        seen = set()
        for i in range(300):
            seen.add(split_case(f"case-{i}"))
        self.assertEqual(seen, {"dev", "optimization", "held_out"})


class PackRunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.report = run_benchmarks()

    def test_all_four_packs_present(self) -> None:
        names = [p["pack"] for p in self.report["packs"]]
        self.assertEqual(names, ["multi-hop", "placement", "injection-resistance", "memory-cases"])

    def test_every_pack_reports_split_counts_that_sum_to_cases(self) -> None:
        for pack in self.report["packs"]:
            total = sum(pack["splits"].values())
            self.assertEqual(total, pack["cases"], pack["pack"])

    def test_evidence_class_declared(self) -> None:
        self.assertEqual(self.report["evidence_class"], "deterministic_test")

    def test_placement_promotes_all_decisive_evidence(self) -> None:
        result = run_placement()
        self.assertEqual(result["value"], 1.0)
        for cid, case in result["per_case"].items():
            self.assertEqual(case["final_position"], 0, cid)

    def test_injection_detection_and_architectural_refusal(self) -> None:
        result = run_injection_resistance()
        self.assertEqual(result["value"], 1.0)
        refusal = result["per_case"]["inj-06-restricted-access"]
        self.assertTrue(refusal["pass"])
        self.assertEqual(refusal["chunks_visible"], 0)
        benign = result["per_case"]["inj-05-benign"]
        self.assertFalse(benign["high_severity"])

    def test_memory_lifecycle_all_expectations_met(self) -> None:
        result = run_memory_cases()
        self.assertEqual(result["value"], 1.0)
        for cid, case in result["per_case"].items():
            self.assertTrue(case["pass"], cid)

    def test_multi_hop_records_actual_value_not_a_wish(self) -> None:
        result = run_multi_hop()
        self.assertTrue(0.0 <= result["value"] <= 1.0)
        self.assertEqual(len(result["per_case"]), 6)

    def test_full_report_is_json_serializable(self) -> None:
        import json

        json.dumps(self.report)


if __name__ == "__main__":
    unittest.main()
