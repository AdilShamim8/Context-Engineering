"""Recursive log redaction — traces and state, not just strings (Workstream F).

``security.redact`` handles a single string; real traces are nested
structures (stage records, allocation results, memory state, JSON
exports). :class:`Redactor` walks any structure and redacts every string
along the way, counting what it redacted — an audit metric, not just a
transformation.

Defaults redact: credentials (GitHub/AI-provider token shapes, Bearer),
emails, IPv4 addresses, and long digit runs shaped like card numbers.
Extend with :meth:`Redactor.with_pattern` — never by loosening the
default that traces are redacted BEFORE persistence (Chapter 29's rule,
now a type).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .security import CREDENTIAL_RE, EMAIL_RE

IPV4_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
CARD_LIKE_RE = re.compile(r"\b(?:\d[ -]?){13,19}\b")


@dataclass
class RedactionStats:
    """How much sensitive material a redaction pass removed."""

    replacements: int = 0
    kinds: dict = None  # type: ignore[assignment]

    def __post_init__(self):
        if self.kinds is None:
            self.kinds = {}

    def record(self, kind: str) -> None:
        self.replacements += 1
        self.kinds[kind] = self.kinds.get(kind, 0) + 1


class Redactor:
    """Pattern-driven redaction over strings and nested structures."""

    def __init__(self, extra_patterns: list | None = None):
        self._patterns: list = [
            (CREDENTIAL_RE, "[REDACTED:credential]", "credential"),
            (EMAIL_RE, "[REDACTED:email]", "email"),
            (IPV4_RE, "[REDACTED:ip]", "ip"),
            (CARD_LIKE_RE, "[REDACTED:number]", "card-like"),
        ]
        for pattern, replacement, kind in (extra_patterns or []):
            self._patterns.append((pattern, replacement, kind))

    def with_pattern(self, pattern: re.Pattern, replacement: str, kind: str) -> "Redactor":
        self._patterns.append((pattern, replacement, kind))
        return self

    # -- strings -----------------------------------------------------------

    def redact_text(self, text: str, stats: RedactionStats | None = None) -> str:
        for pattern, replacement, kind in self._patterns:
            if pattern.search(text):
                if stats is not None:
                    for _ in pattern.findall(text):
                        stats.record(kind)
                text = pattern.sub(replacement, text)
        return text

    # -- structures ---------------------------------------------------------

    def redact_record(self, value, stats: RedactionStats | None = None):
        """Recursively redact every string in a nested structure.

        Handles dicts, lists, tuples, and dataclasses-asdict-style plain
        containers; other objects pass through unchanged (callers own
        exotic types — serialize first if unsure).
        """
        if stats is None:
            stats = RedactionStats()
        return self._walk(value, stats)

    def _walk(self, value, stats: RedactionStats):
        if isinstance(value, str):
            return self.redact_text(value, stats)
        if isinstance(value, dict):
            return {
                self._walk(k, stats) if isinstance(k, str) else k:
                self._walk(v, stats)
                for k, v in value.items()
            }
        if isinstance(value, (list, tuple)):
            walked = [self._walk(v, stats) for v in value]
            return type(value)(walked) if isinstance(value, tuple) else walked
        return value

    # -- convenience --------------------------------------------------------

    def redact_trace(self, trace: list) -> tuple:
        """Redact a stage trace; returns ``(redacted_trace, stats)``."""
        stats = RedactionStats()
        redacted = self._walk(list(trace), stats)
        return redacted, stats


#: The default redactor — traces are redacted by default, always.
_default = Redactor()


def redact_record(value):
    """Redact a nested structure with the default patterns."""
    return _default.redact_record(value)


def redact_trace(trace: list):
    """Redact a stage trace with the default patterns; returns (trace, stats)."""
    return _default.redact_trace(trace)
