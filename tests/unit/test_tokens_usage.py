"""Tests for token usage records and tool-schema overhead (Workstream B)."""

from __future__ import annotations

import unittest

from context_engineering.tokens import (
    TokenUsage,
    estimate_tool_schema_tokens,
    heuristic_token_count,
    tool_definitions_overhead,
)


class TokenUsageTests(unittest.TestCase):
    def test_totals_and_default_source(self) -> None:
        usage = TokenUsage(prompt_tokens=120, completion_tokens=30)
        self.assertEqual(usage.total, 150)
        self.assertFalse(usage.exact)
        self.assertEqual(usage.source, "estimate")
        self.assertIn("estimated", usage.label)

    def test_provider_usage_is_exact_and_attributed(self) -> None:
        usage = TokenUsage.from_provider(1200, 340, model="test-model-1")
        self.assertTrue(usage.exact)
        self.assertEqual(usage.source, "provider:test-model-1")
        self.assertEqual(usage.total, 1540)
        self.assertIn("exact", usage.label)

    def test_estimates_never_masquerade_as_exact(self) -> None:
        # The evidence-class separation is the point of the type.
        estimate = TokenUsage(prompt_tokens=100)
        measured = TokenUsage.from_provider(100, 0, model="m")
        self.assertNotEqual(estimate.exact, measured.exact)
        self.assertNotEqual(estimate.label, measured.label)


class ToolSchemaOverheadTests(unittest.TestCase):
    def _schema(self, n_params: int) -> dict:
        return {
            "name": "lookup_policy",
            "description": "Look up a company policy document by topic.",
            "parameters": {
                "type": "object",
                "properties": {
                    f"param_{i}": {"type": "string", "description": f"parameter {i}"}
                    for i in range(n_params)
                },
            },
        }

    def test_empty_schema_costs_nothing(self) -> None:
        self.assertEqual(estimate_tool_schema_tokens({}), 0)
        self.assertEqual(estimate_tool_schema_tokens(None), 0)

    def test_base_cost_at_least_serialized_estimate(self) -> None:
        schema = self._schema(0)
        floor = heuristic_token_count(
            __import__("json").dumps(schema, sort_keys=True, separators=(",", ":"))
        )
        self.assertGreaterEqual(estimate_tool_schema_tokens(schema), floor)

    def test_parameters_add_structural_penalty(self) -> None:
        zero = estimate_tool_schema_tokens(self._schema(0))
        three = estimate_tool_schema_tokens(self._schema(3))
        six = estimate_tool_schema_tokens(self._schema(6))
        self.assertGreater(three, zero)
        self.assertGreater(six, three)

    def test_bundle_totals(self) -> None:
        tools = [self._schema(1), {"name": "tiny", "description": "t"}]
        entries = tool_definitions_overhead(tools)
        self.assertEqual(entries[-1][0], "__total__")
        total = entries[-1][1]
        self.assertEqual(total, sum(tokens for _, tokens in entries[:-1]))
        self.assertGreater(total, 0)

    def test_bundle_empty(self) -> None:
        self.assertEqual(tool_definitions_overhead([]), [("__total__", 0)])


if __name__ == "__main__":
    unittest.main()
