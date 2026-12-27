"""Tests for structured component metadata (Workstream B).

Pins the additive contract: existing construction still works, the new
fields default cleanly, and ``describe()`` merges the mission's metadata
requirements — timestamp, relevance, access scope, selection reason —
with the base provenance view, keeping estimate/exact token sourcing
explicit.
"""

from __future__ import annotations

import unittest

from context_engineering.context import (
    ComponentKind,
    ContextComponent,
    SourceRef,
    TrustLevel,
)


class AdditiveFieldTests(unittest.TestCase):
    def test_existing_construction_unchanged(self) -> None:
        comp = ContextComponent("e1", ComponentKind.EVIDENCE, "text")
        self.assertEqual(comp.priority, 5)
        self.assertEqual(comp.trust, TrustLevel.NEUTRAL)
        self.assertEqual(comp.timestamp, "")
        self.assertIsNone(comp.relevance)
        self.assertEqual(comp.access_scope, "")
        self.assertEqual(comp.selection_reason, "")

    def test_new_fields_populated(self) -> None:
        comp = ContextComponent(
            "e1", ComponentKind.EVIDENCE, "text",
            timestamp="2026-12-27T10:00:00",
            relevance=0.87,
            access_scope="tenant:acme",
            selection_reason="top relevance for query terms",
        )
        self.assertEqual(comp.timestamp, "2026-12-27T10:00:00")
        self.assertAlmostEqual(comp.relevance, 0.87)
        self.assertEqual(comp.access_scope, "tenant:acme")
        self.assertTrue(comp.selection_reason)

    def test_with_content_preserves_metadata(self) -> None:
        comp = ContextComponent(
            "e1", ComponentKind.EVIDENCE, "long text " * 20,
            relevance=0.5, selection_reason="kept",
        )
        shorter = comp.with_content("short")
        self.assertEqual(shorter.relevance, 0.5)
        self.assertEqual(shorter.selection_reason, "kept")
        self.assertEqual(shorter.cached_tokens, None)


class DescribeTests(unittest.TestCase):
    def test_base_view_fields(self) -> None:
        comp = ContextComponent(
            "e1", ComponentKind.EVIDENCE, "vacation carryover text",
            source=SourceRef(source_id="hr-vacation-v3", version="3", effective_date="2026-02-01"),
        )
        info = comp.describe()
        self.assertEqual(info["id"], "e1")
        self.assertEqual(info["kind"], "evidence")
        self.assertEqual(info["trust"], "neutral")
        self.assertEqual(info["token_source"], "estimate")
        self.assertIn("hr-vacation-v3 v3 (2026-02-01)", info["provenance"])

    def test_optional_fields_included_when_set(self) -> None:
        comp = ContextComponent(
            "e1", ComponentKind.EVIDENCE, "text",
            timestamp="2026-12-27T10:00:00", relevance=0.9,
            access_scope="tenant:acme", selection_reason="kept: relevance",
        )
        info = comp.describe()
        self.assertEqual(info["timestamp"], "2026-12-27T10:00:00")
        self.assertAlmostEqual(info["relevance"], 0.9)
        self.assertEqual(info["access_scope"], "tenant:acme")
        self.assertEqual(info["selection_reason"], "kept: relevance")

    def test_optional_fields_omitted_when_unset(self) -> None:
        info = ContextComponent("e1", ComponentKind.EVIDENCE, "text").describe()
        for key in ("timestamp", "relevance", "access_scope", "selection_reason"):
            self.assertNotIn(key, info)

    def test_exact_token_source_honored(self) -> None:
        comp = ContextComponent("e1", ComponentKind.EVIDENCE, "text")
        comp.metadata["token_source"] = "tokenizer:cl100k_base"
        self.assertEqual(comp.describe()["token_source"], "tokenizer:cl100k_base")


if __name__ == "__main__":
    unittest.main()
