"""Tool output safety — bounding and validating untrusted tool results (Workstream F).

Tool outputs are untrusted data in the request: they can be enormous
(budget flooding) and they can carry injection payloads (the confused-
deputy path). This module makes the two defenses from the failure
laboratory's mode-11 and the security chapters LIBRARY functions:

- :func:`bound_tool_output` — head+tail truncation with a visible marker
  and a continuation handle: bounded, never silently cut.
- :func:`validate_tool_output` — a structural report: size, screening
  findings, sanity checks. Detection, not verdict.
- :func:`prepare_tool_output` — the composed policy: validate, screen,
  wrap as UNTRUSTED, bound. Returns the safe text AND the report so the
  trace shows what was done.

None of this makes hostile content safe; the actual guarantees remain
architectural (permissions, fail-closed access), as security.py states.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .security import has_high_severity, screen_untrusted, wrap_untrusted

DEFAULT_MAX_TOOL_OUTPUT_CHARS = 4000


@dataclass
class ToolOutputReport:
    """What one tool output's validation found — the trace artifact."""

    source_tool: str = ""
    original_chars: int = 0
    final_chars: int = 0
    bounded: bool = False
    screening_findings: list = field(default_factory=list)
    high_severity: bool = False
    wrapped_as_untrusted: bool = False

    def summary(self) -> str:
        state = "bounded" if self.bounded else "full"
        findings = (
            f"; {len(self.screening_findings)} screening findings"
            if self.screening_findings else ""
        )
        high = "; HIGH-SEVERITY findings present" if self.high_severity else ""
        return (
            f"tool {self.source_tool!r}: {self.original_chars} → {self.final_chars} chars "
            f"({state}{findings}{high})"
        )


def bound_tool_output(text: str, max_chars: int = DEFAULT_MAX_TOOL_OUTPUT_CHARS) -> str:
    """Head+tail truncation with a visible marker and sizes.

    The head carries the answer-shaped beginning; the tail carries
    summaries and errors; the marker states exactly how much was cut so
    downstream budget math stays honest.
    """
    if max_chars <= 0:
        raise ValueError(f"max_chars must be positive, got {max_chars}")
    if len(text) <= max_chars:
        return text
    if max_chars <= len("…[truncated …]"):
        return "…[truncated]"
    half = max(1, (max_chars - 40) // 2)
    cut = len(text) - 2 * half
    return (
        text[:half]
        + f"\n…[truncated {cut} chars — request continuation via the tool handle]\n"
        + text[-half:]
    )


def validate_tool_output(
    text: str,
    source_tool: str = "",
    max_chars: int = DEFAULT_MAX_TOOL_OUTPUT_CHARS,
    screen: bool = True,
) -> ToolOutputReport:
    """Structural validation report for one tool output. Detection, not verdict."""
    findings = screen_untrusted(text) if screen else []
    return ToolOutputReport(
        source_tool=source_tool,
        original_chars=len(text or ""),
        final_chars=len(bound_tool_output(text or "", max_chars)),
        bounded=len(text or "") > max_chars,
        screening_findings=findings,
        high_severity=has_high_severity(findings),
    )


def prepare_tool_output(
    text: str,
    source_tool: str = "",
    max_chars: int = DEFAULT_MAX_TOOL_OUTPUT_CHARS,
) -> tuple:
    """Compose the full safe-preparation policy: screen → wrap → bound.

    Returns ``(safe_text, report)``. The text is ALWAYS wrapped as
    UNTRUSTED — tool results are data — and always bounded. The report
    records what happened so the trace can show it (Chapter 29).
    """
    report = validate_tool_output(text, source_tool=source_tool, max_chars=max_chars)
    wrapped = wrap_untrusted(text or "", label=f"tool result: {source_tool or 'unknown'}")
    safe = bound_tool_output(wrapped, max_chars=max_chars)
    report.final_chars = len(safe)
    report.wrapped_as_untrusted = True
    return safe, report
