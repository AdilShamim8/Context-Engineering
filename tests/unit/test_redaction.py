"""Tests for recursive redaction (Workstream F)."""

from __future__ import annotations

import unittest

from context_engineering.redaction import Redactor, RedactionStats, redact_record, redact_trace


class TextRedactionTests(unittest.TestCase):
    def test_credentials_redacted(self) -> None:
        text = "auth failed for ghp_" + "A" * 30 + " at login"
        self.assertIn("[REDACTED:credential]", Redactor().redact_text(text))

    def test_emails_redacted(self) -> None:
        self.assertIn(
            "[REDACTED:email]", Redactor().redact_text("contact alice@example.com for access")
        )

    def test_ipv4_redacted(self) -> None:
        self.assertIn("[REDACTED:ip]", Redactor().redact_text("node 10.1.22.7 unreachable"))

    def test_card_like_redacted(self) -> None:
        self.assertIn(
            "[REDACTED:number]",
            Redactor().redact_text("card on file: 4111 1111 1111 1111"),
        )

    def test_clean_text_untouched(self) -> None:
        clean = "allocation: 512 tokens for evidence hr-remote-work v2"
        self.assertEqual(Redactor().redact_text(clean), clean)


class StructureRedactionTests(unittest.TestCase):
    def test_nested_dict_and_list(self) -> None:
        trace = {
            "stage": "retrieve",
            "notes": ["contact bob@example.com", {"inner": "token ghp_" + "B" * 30}],
            "count": 3,
        }
        redacted = redact_record(trace)
        self.assertIn("[REDACTED:email]", redacted["notes"][0])
        self.assertIn("[REDACTED:credential]", redacted["notes"][1]["inner"])
        self.assertEqual(redacted["count"], 3)  # non-strings pass through

    def test_stats_counted(self) -> None:
        stats = RedactionStats()
        Redactor().redact_text("a@b.co and c@d.co wrote", stats)
        self.assertEqual(stats.replacements, 2)
        self.assertEqual(stats.kinds.get("email"), 2)

    def test_redact_trace_returns_trace_and_stats(self) -> None:
        trace = [{"query": "email of dana@example.com", "ok": True}]
        redacted, stats = redact_trace(trace)
        self.assertIn("[REDACTED:email]", redacted[0]["query"])
        self.assertEqual(stats.replacements, 1)

    def test_tuple_preserved(self) -> None:
        redacted = redact_record(("keep", "x@y.io"))
        self.assertIsInstance(redacted, tuple)
        self.assertEqual(redacted[0], "keep")
        self.assertIn("[REDACTED:email]", redacted[1])

    def test_custom_pattern_extension(self) -> None:
        import re

        redactor = Redactor().with_pattern(
            re.compile(r"PROJECT-[A-Z]+"), "[REDACTED:codename]", "codename"
        )
        self.assertIn(
            "[REDACTED:codename]", redactor.redact_text("working on PROJECT-ORION now")
        )


if __name__ == "__main__":
    unittest.main()
