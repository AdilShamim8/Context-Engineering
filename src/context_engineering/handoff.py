"""Context handoffs — transferring what matters between agents (Workstream E).

A handoff is the anti-transcript: instead of forwarding a bloated
conversation, the sending agent distills the state the receiver needs —
brief, findings (claim + source + confidence), constraints, open
questions, next step — and ONLY that. The receiver rebuilds its working
context from structured fields, never from raw history.

Isolation properties:

- ``to_context_components`` builds exclusively from the handoff's own
  fields; there is no code path that attaches conversation history.
- Size is bounded by the fields, not the conversation the handoff came
  from (contrast E9's full-history baseline).
- Everything lands as TRUSTED STATE components: a handoff is
  application-authored structure, not retrieved data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .context import ComponentKind, ContextComponent, TrustLevel


@dataclass
class Finding:
    """One distilled fact with its provenance — the unit of transferable knowledge."""

    claim: str
    source: str = ""
    confidence: float = 1.0

    def render(self) -> str:
        source = f" (source: {self.source})" if self.source else ""
        confidence = f" (confidence: {self.confidence:.2f})" if self.confidence < 1.0 else ""
        return f"- {self.claim}{source}{confidence}"


@dataclass
class ContextHandoff:
    """What one agent hands the next one: brief, findings, constraints, next step."""

    brief: str = ""
    findings: list = field(default_factory=list)      # list[Finding]
    constraints: list = field(default_factory=list)  # hard rules that must survive
    open_questions: list = field(default_factory=list)
    next_step: str = ""
    source_task_id: str = ""

    def to_context_components(self) -> list:
        """Render the handoff as STATE components for the receiving agent.

        Constraints are rendered FIRST — pinned ahead of findings, the
        same ordering discipline as any other request (Ch. 13).
        """
        components: list = []
        if self.constraints:
            components.append(ContextComponent(
                id="handoff-constraints", kind=ComponentKind.STATE,
                content="Hard constraints (pinned):\n" + "\n".join(
                    f"- {c}" for c in self.constraints
                ),
                priority=0, trust=TrustLevel.TRUSTED, selection_reason="handoff: pinned constraints",
            ))
        if self.brief:
            components.append(ContextComponent(
                id="handoff-brief", kind=ComponentKind.STATE,
                content=f"Task brief: {self.brief}",
                priority=0, trust=TrustLevel.TRUSTED, selection_reason="handoff: task brief",
            ))
        if self.findings:
            components.append(ContextComponent(
                id="handoff-findings", kind=ComponentKind.STATE,
                content="Findings so far:\n" + "\n".join(f.render() for f in self.findings),
                priority=1, trust=TrustLevel.TRUSTED, selection_reason="handoff: distilled findings",
            ))
        if self.open_questions:
            components.append(ContextComponent(
                id="handoff-open-questions", kind=ComponentKind.STATE,
                content="Open questions:\n" + "\n".join(f"- {q}" for q in self.open_questions),
                priority=2, trust=TrustLevel.TRUSTED, selection_reason="handoff: open questions",
            ))
        if self.next_step:
            components.append(ContextComponent(
                id="handoff-next-step", kind=ComponentKind.STATE,
                content=f"Next step: {self.next_step}",
                priority=0, trust=TrustLevel.TRUSTED, selection_reason="handoff: next step",
            ))
        return components

    @classmethod
    def from_checkpoint(cls, checkpoint) -> "ContextHandoff":
        """Build a handoff from an orchestrator checkpoint.

        Defensive by design: checkpoints carry task id, done stages, and
        outputs; anything missing renders as empty rather than raising —
        a handoff is a best-effort distillation, not a schema guarantee.
        """
        outputs = dict(getattr(checkpoint, "outputs", {}) or {})
        remaining = getattr(checkpoint, "remaining_stages", None) or []
        brief = outputs.get("brief", "")
        constraints = outputs.get("constraints", [])
        next_step = f"resume at {remaining[0]}" if remaining else "task complete"
        return cls(
            brief=brief,
            constraints=list(constraints),
            next_step=next_step,
            source_task_id=getattr(checkpoint, "task_id", ""),
        )

    def token_estimate(self) -> int:
        return sum(c.token_count() for c in self.to_context_components())
