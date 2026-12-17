"""Tests for canonical citation validation (citations.py).

These pin the defect fix: substring identity is gone; exact canonical
IDs, duplicates, fabricated/ambiguous IDs, cross-tenant references, and
the explicit abstention contract are enforced.
"""

from __future__ import annotations

import unittest

from context_engineering.citations import (
    ABSTENTION_PREFIX,
    canonical_citation_id,
    extract_citation_ids,
    is_abstention,
    validate_citations,
)


class CanonicalIdTests(unittest.TestCase):
    def test_full_format_extracts_source_id(self) -> None:
        self.assertEqual(canonical_citation_id("hr-remote-work v2 (2026-08-14)"), "hr-remote-work")

    def test_version_without_date(self) -> None:
        self.assertEqual(canonical_citation_id("security-incident-report-2026-07 v1"), "security-incident-report-2026-07")

    def test_bare_id_falls_back_to_raw(self) -> None:
        self.assertEqual(canonical_citation_id("hr-remote-work"), "hr-remote-work")

    def test_id_containing_v2_does_not_split_early(self) -> None:
        self.assertEqual(canonical_citation_id("policy-v2-guide v1"), "policy-v2-guide")

    def test_extract_preserves_order_and_duplicates(self) -> None:
        ids = extract_citation_ids(["a-doc v1", "b-doc v2", "a-doc v1"])
        self.assertEqual(ids, ["a-doc", "b-doc", "a-doc"])


class AbstentionContractTests(unittest.TestCase):
    def test_exact_responder_sentence_is_abstention(self) -> None:
        self.assertTrue(is_abstention("INSUFFICIENT CONTEXT — no evidence available to answer."))

    def test_prefix_is_abstention(self) -> None:
        self.assertTrue(is_abstention("INSUFFICIENT CONTEXT"))

    def test_mid_sentence_word_is_not_abstention(self) -> None:
        # The legacy check ("INSUFFICIENT" anywhere, case-insensitive)
        # misread this as a refusal.
        self.assertFalse(is_abstention("The budget was INSUFFICIENT for the trip."))

    def test_lowercase_mention_is_not_abstention(self) -> None:
        self.assertFalse(is_abstention("insufficient planning caused the delay"))

    def test_empty_and_none_safe(self) -> None:
        self.assertFalse(is_abstention(""))
        self.assertFalse(is_abstention(None))

    def test_prefix_constant_matches_contract(self) -> None:
        self.assertEqual(ABSTENTION_PREFIX, "INSUFFICIENT CONTEXT")


class ValidationTests(unittest.TestCase):
    def test_exact_match_passes(self) -> None:
        report = validate_citations(
            ["hr-remote-work v2 (2026-08-14)"], expected_sources=["hr-remote-work"]
        )
        self.assertTrue(report.ok)

    def test_the_defect_substring_no_longer_passes(self) -> None:
        # A well-formed but FABRICATED citation: "hr-remote-work-v99" was
        # never retrieved. Legacy substring matching accepted it because
        # it merely contains "hr-remote-work". Fabrication detection needs
        # the authorized set — that is exactly what it is for.
        report = validate_citations(
            ["hr-remote-work-v99 v1 (2026-01-01)"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work"],
        )
        self.assertFalse(report.ok)
        self.assertIn("hr-remote-work", report.missing)
        self.assertIn("hr-remote-work-v99", report.unsupported)

    def test_malformed_citation_falls_back_to_raw_and_is_flagged(self) -> None:
        # No " v<digits>" pattern: canonicalization keeps the raw string,
        # which can never equal a real source ID.
        report = validate_citations(
            ["hr-remote-work-v99 (fabricated)"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work"],
        )
        self.assertIn("hr-remote-work-v99 (fabricated)", report.unsupported)

    def test_prefix_id_is_not_satisfied_by_longer_id(self) -> None:
        report = validate_citations(
            ["hr-remote-work v2"], expected_sources=["hr-remote"]
        )
        self.assertFalse(report.ok)
        self.assertIn("hr-remote", report.missing)

    def test_duplicates_flagged(self) -> None:
        report = validate_citations(
            ["a-doc v1", "a-doc v2"], expected_sources=["a-doc"]
        )
        self.assertIn("a-doc", report.duplicates)
        self.assertFalse(report.ok)

    def test_fabricated_id_against_authorized_sources(self) -> None:
        report = validate_citations(
            ["hr-remote-work v2", "made-up-doc v1"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work", "hr-vacation"],
        )
        self.assertFalse(report.ok)
        self.assertIn("made-up-doc", report.unsupported)

    def test_cross_tenant_reference_is_unsupported(self) -> None:
        report = validate_citations(
            ["security-incident-report-2026-07 v1"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work"],
        )
        self.assertFalse(report.ok)
        self.assertIn("security-incident-report-2026-07", report.unsupported)

    def test_ambiguous_id_names_candidates(self) -> None:
        report = validate_citations(
            ["hr-remote v1"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work", "hr-vacation"],
        )
        self.assertIn("hr-remote", report.unsupported)
        self.assertEqual(report.ambiguous, [("hr-remote", ["hr-remote-work"])])
        failures = report.failures()
        self.assertTrue(any("ambiguous" in f and "hr-remote-work" in f for f in failures))

    def test_extra_citation_tolerated_without_authorized_set(self) -> None:
        # Without authorized_sources, additional citations are legitimate.
        report = validate_citations(
            ["hr-remote-work v2", "hr-vacation v3"],
            expected_sources=["hr-remote-work"],
        )
        self.assertTrue(report.ok)

    def test_failure_messages_are_level_attributed(self) -> None:
        report = validate_citations(
            ["made-up-doc v1"],
            expected_sources=["hr-remote-work"],
            authorized_sources=["hr-remote-work"],
        )
        failures = report.failures()
        self.assertIn("expected source not cited: 'hr-remote-work'", failures)
        self.assertIn("unsupported citation ID: 'made-up-doc'", failures)


if __name__ == "__main__":
    unittest.main()
