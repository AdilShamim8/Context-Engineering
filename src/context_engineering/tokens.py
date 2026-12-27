"""Approximate token-count estimation (Chapter 2).

Limitations (stated honestly, because this is a planning tool):

- This is NOT a tokenizer. Real tokenizers are model-specific byte-pair
  encodings; exact counts come from the provider's tokenizer for the exact
  model you call.
- The heuristic takes two widely used rules of thumb and uses the larger:
  roughly one token per four characters, and roughly 1.3 tokens per
  whitespace-delimited word (sub-word splits make words cost more than one
  token on average).
- Estimates are monotone: longer text never estimates to fewer tokens.
  That property is what makes budgeting decisions safe.

Use `heuristic_token_count` for capacity planning and allocation. Use
`make_estimator(exact=True)` when an optional real tokenizer is installed;
it degrades gracefully to the heuristic when the dependency is absent.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

_WORD_RE = re.compile(r"\S+")


def heuristic_token_count(text: str) -> int:
    """Estimate the token count of ``text`` without a model-specific tokenizer.

    Combines a characters-per-token floor (~4 chars/token for English prose
    on modern tokenizers) with a words-based estimate (~1.3 tokens/word) and
    takes the larger, so both prose-heavy and structure-heavy text are
    handled conservatively. Returns 0 for empty input.
    """
    if not text:
        return 0
    by_chars = len(text) / 4.0
    by_words = len(_WORD_RE.findall(text)) * 1.3
    return max(1, int(round(max(by_chars, by_words))))


def make_estimator(exact: bool = False):
    """Return a token-estimating callable.

    With ``exact=True``, attempts to load the optional ``tiktoken`` package
    and returns an exact counter for a common modern encoding; if tiktoken
    is not installed, falls back to :func:`heuristic_token_count`. Either
    way, the returned callable maps ``str -> int``.

    Even the "exact" count is only exact for the encoding it uses: different
    models and providers tokenize differently. Verify against your actual
    provider's tokenizer before committing to hard limits.
    """
    if exact:
        try:  # optional dependency; never required by the curriculum
            import tiktoken  # type: ignore

            encoding = tiktoken.get_encoding("cl100k_base")

            def _exact(text: str) -> int:
                return len(encoding.encode(text))

            return _exact
        except Exception:
            pass  # fall through to the heuristic
    return heuristic_token_count


# ---------------------------------------------------------------------------
# Workstream B: usage records with provenance, and tool-schema overhead
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TokenUsage:
    """A token count that knows where it came from.

    Budgets are PLANNED with estimates, but billing and hard limits are
    ENFORCED with provider-reported usage. The ``exact`` flag and
    ``source`` string keep those two evidence classes separate, so an
    estimate can never masquerade as a measured cost (the same discipline
    as the evaluation suite's evidence categories).

    ``source`` conventions: ``"estimate"`` for heuristics,
    ``"tokenizer:<name>"`` for a local exact tokenizer, and
    ``"provider:<model>"`` for numbers reported back by the API.
    """

    prompt_tokens: int = 0
    completion_tokens: int = 0
    exact: bool = False
    source: str = "estimate"

    @property
    def total(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @property
    def label(self) -> str:
        return ("exact" if self.exact else "estimated") + f" ({self.source})"

    @classmethod
    def from_provider(cls, prompt_tokens: int, completion_tokens: int, model: str) -> "TokenUsage":
        """Record usage exactly as a provider reported it."""
        return cls(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            exact=True,
            source=f"provider:{model}",
        )


def estimate_tool_schema_tokens(schema: dict) -> int:
    """Estimate the context overhead of one tool definition.

    Tool definitions ride along in every tool-enabled request as JSON —
    names, descriptions, parameter schemas, enums. Their cost is the
    serialized schema plus a structural penalty per parameter: nested
    JSON fragments (quotes, braces, nested keys) tokenize less densely
    than prose. Budget accordingly — five tools can consume hundreds of
    tokens before any evidence is retrieved.
    """
    if not schema:
        return 0
    serialized = json.dumps(schema, sort_keys=True, separators=(",", ":"))
    base = heuristic_token_count(serialized)
    params = schema.get("parameters", schema.get("input_schema", {}))
    n_params = len(params.get("properties", {})) if isinstance(params, dict) else 0
    return base + 2 * n_params


def tool_definitions_overhead(tool_schemas: list) -> list:
    """Per-tool overhead records plus the total, for budget planning.

    Returns a list of ``(name, tokens)`` pairs followed by the total in
    the last entry named ``__total__`` — a shape that renders directly
    into allocation reports and the CLI budget view.
    """
    entries = []
    total = 0
    for schema in tool_schemas or []:
        name = schema.get("name", schema.get("function", {}).get("name", "unnamed-tool"))
        cost = estimate_tool_schema_tokens(schema)
        entries.append((name, cost))
        total += cost
    entries.append(("__total__", total))
    return entries
