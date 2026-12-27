"""DSPy-style context selection program (Workstream C).

The DSPy track's second declarative program: given candidate context
components and a token budget, SELECT what enters the request — the
modular-pipeline / context-selection demonstration the mission asks
for. Like the QA program, it has:

- a SIGNATURE declared as data (inputs/outputs with types),
- a deterministic offline implementation behind it (greedy
  priority-then-fit selection, mirroring ``budget.allocate``'s policy),
- an honest label: the offline program is a teaching mirror of the
  budgeter, not a model.

With the optional ``dspy`` package and a provider, the same signature
materializes for a model-backed selector (``to_dspy``); live behavior
remains NOT RUN in repository CI, per the track's protocol.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from ..adapters.dspy_track import SignatureSpec

#: The selection program's signature: candidates + budget in, selected
#: ids + rationale out. The rationale output is deliberate — a selector
#: that cannot explain itself cannot be debugged.
NIMBUS_SELECTION_SIGNATURE = {
    "inputs": {"candidates": list, "budget_tokens": int},
    "outputs": {"selected_ids": list, "rationale": str},
}


def selection_signature() -> SignatureSpec:
    return SignatureSpec(
        inputs=dict(NIMBUS_SELECTION_SIGNATURE["inputs"]),
        outputs=dict(NIMBUS_SELECTION_SIGNATURE["outputs"]),
    )


@dataclass
class SelectionCandidate:
    """One selectable component, summarized for the program."""

    component_id: str
    tokens: int
    priority: int = 5
    required: bool = False  # must-include (instructions, safety)


def deterministic_selection_program(
    candidates: list, budget_tokens: int
) -> dict:
    """Greedy priority-then-fit selection with an explainable rationale.

    Policy (mirrors the budgeter's, stated for teaching):

    1. Required candidates enter first, whatever they cost.
    2. Remaining candidates sort by priority (0 = most important), ties
       by cheaper-first; each enters whole if it fits.
    3. The rationale names the rule that decided each component —
       selection traces, not vibes.
    """
    if budget_tokens < 0:
        raise ValueError(f"budget_tokens must be non-negative, got {budget_tokens}")
    selected: list = []
    rationale: list = []
    remaining = budget_tokens

    required = [c for c in candidates if c.required]
    for cand in required:
        selected.append(cand.component_id)
        remaining -= cand.tokens
        rationale.append(f"{cand.component_id}: required (always included)")
    if remaining < 0:
        rationale.append(
            f"WARNING: required components exceed the budget by {-remaining} tokens"
        )

    optional = sorted(
        (c for c in candidates if not c.required),
        key=lambda c: (c.priority, c.tokens, c.component_id),
    )
    for cand in optional:
        if cand.tokens <= remaining:
            selected.append(cand.component_id)
            remaining -= cand.tokens
            rationale.append(
                f"{cand.component_id}: priority {cand.priority} fit"
            )
        else:
            rationale.append(
                f"{cand.component_id}: dropped — needs {cand.tokens} tokens, "
                f"only {remaining} remain"
            )

    return {
        "selected_ids": selected,
        "rationale": "\n".join(rationale),
        "tokens_used": budget_tokens - max(0, remaining),
        "tokens_remaining": max(0, remaining),
    }
