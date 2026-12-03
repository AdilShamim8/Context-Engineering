#!/usr/bin/env python3
"""Lab 13 — Ordering and Compression Under Budget (runnable harness).

Companion to labs/lab-13-ordering-and-compression/README.md. Builds the
lab's bundle (instructions, ~600-token policy, three chatty fillers, a tool
result with the meeting time buried mid-payload) and runs both experiments,
printing allocation reports and span evidence for your two-table report.

Prediction-first: fill in the PREDICTION_* constants BEFORE running.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-13-ordering-and-compression/experiment.py
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTION_EXP1 = "which ordering cuts a filler's head, which its tail: <predict>"
PREDICTION_EXP2 = "truncation keeps __; compression keeps __: <predict>"
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.assembly import OrderingStrategy, assemble  # noqa: E402
from context_engineering.budget import ContextBudget, allocate  # noqa: E402
from context_engineering.compression import extractive_compress  # noqa: E402
from context_engineering.context import (  # noqa: E402
    ComponentKind,
    ContextComponent,
    SourceRef,
    TrustLevel,
)

POLICY_TEXT = (
    "Travel Reimbursement Policy, version 3, effective 2026-09-01. "
    "All reimbursement claims must be submitted within 30 days of the expense date. "
    "The per-diem meal allowance is 68 dollars for domestic travel and 82 dollars for "
    "international travel. Economy flights are the default for trips under six hours. "
    "Business class requires director approval recorded before booking, not after. "
    "Hotel bookings are capped at 180 dollars per night in tier-one cities and "
    "140 dollars per night elsewhere. Receipts are mandatory for every claim above "
    "25 dollars; itemized receipts are required above 100 dollars. Currency "
    "conversion uses the corporate rate table published on the first day of the "
    "expense month. Claims submitted after the 30-day window are rejected "
    "automatically and must be refiled with a written exception from finance. "
    "This policy supersedes version 2 in full; conflicts resolve to this document. "
    "Mileage reimbursement follows the standard corporate rate per kilometer and "
    "requires odometer photos at trip start and end. Rental cars must be booked "
    "through the corporate portal; third-party bookings are not reimbursed. "
    "Airport transfers are reimbursable up to 60 dollars per trip. Group travel "
    "bookings exceeding five travelers require a named trip coordinator. Advance "
    "payments are limited to 80 percent of the estimated total and settle on the "
    "final claim. Policy questions route to the finance helpdesk queue TRAVEL-3."
)

FILLER_TEXTS = [
    ("catering-notes", "Team catering preferences collected for the quarter: "
     "vegetarian options are consistently popular, two team members avoid gluten, "
     "and the Friday pizza tradition continues by popular vote with a rotating "
     "topping schedule managed by the office manager team."),
    ("allhands-minutes", "All-hands minutes: leadership reviewed the quarter, "
     "praised the platform team for latency work, mentioned the upcoming offsite "
     "in tentative terms, and answered three pre-submitted questions about hiring "
     "plans and one about the coffee machines that nobody remembers asking."),
    ("parking-update", "Parking garage update: level B2 reopens Monday after "
     "resurfacing, electric vehicle chargers on level C are first-come-first-served, "
     "and the bicycle room now has a repair stand donated by facilities, which is "
     "nice, along with the usual reminders about badge tapping on every door."),
]

TOOL_RESULT_TEXT = (
    "calendar_tool output: fetched 14 events for week of 2026-12-07. "
    "Monday: sprint planning 10:00, budget review 14:00. Tuesday: design review "
    "11:00, one-on-ones 15:00-17:00. Wednesday: THE ALL-TEAM DEMO IS AT 15:30 "
    "IN AUDITORIUM B with a 15-minute buffer beforehand for setup and a dry run. "
    "Thursday: retro 10:00, vendor call 13:00. Friday: office hours 09:00-11:00, "
    "release freeze begins 16:00. Total tokens: approximately 400 for this payload."
)


def build_bundle() -> list[ContextComponent]:
    policy_source = SourceRef(
        source_id="finance-travel-v3",
        title="Travel Reimbursement Policy v3",
        version="3",
        effective_date="2026-09-01",
    )
    components = [
        ContextComponent(
            id="instructions",
            kind=ComponentKind.INSTRUCTION,
            content=(
                "You are the Nimbus Dynamics policy assistant. Answer only from "
                "the provided evidence. Cite the policy version for every claim. "
                "If the evidence does not answer the question, say so plainly."
            ),
            priority=0,
            trust=TrustLevel.TRUSTED,
        ),
        ContextComponent(
            id="policy-travel-v3",
            kind=ComponentKind.EVIDENCE,
            content=POLICY_TEXT,
            priority=1,
            trust=TrustLevel.NEUTRAL,
            source=policy_source,
        ),
        ContextComponent(
            id="calendar-tool-result",
            kind=ComponentKind.TOOL_RESULT,
            content=TOOL_RESULT_TEXT,
            priority=2,
            trust=TrustLevel.UNTRUSTED,
        ),
    ]
    for i, (fid, text) in enumerate(FILLER_TEXTS):
        components.append(
            ContextComponent(
                id=f"filler-{fid}",
                kind=ComponentKind.EVIDENCE,
                content=text,
                priority=3 + i,
                trust=TrustLevel.NEUTRAL,
            )
        )
    return components


def report(result) -> str:
    lines = []
    for rec in result.records:
        lines.append(
            f"    {rec.component_id:<24} {rec.action:<10} "
            f"{rec.tokens_included:>4}/{rec.tokens_original:<4} {rec.reason}"
        )
    return "\n".join(lines)


def run_experiment_1(components: list[ContextComponent]) -> None:
    print("=" * 72)
    print("EXPERIMENT 1 — order decides who gets cut")
    print(f"  PREDICTION: {PREDICTION_EXP1}")
    # Instructions + policy + tool result fit; the fillers fight for the rest.
    budget = ContextBudget(total_tokens=700, reserved_output_tokens=64, safety_margin_tokens=0)
    print(f"  Budget: {budget.total_tokens} tokens (output reserve {budget.reserved_output_tokens})")
    for strategy in OrderingStrategy:
        ac = assemble(components, strategy=strategy)
        order = list(ac.spans.keys())
        in_order = [next(c for c in components if c.id ==cid) for cid in order]
        result = allocate(in_order, budget)
        kept = [r.component_id for r in result.records if r.action not in ("dropped", "skipped")]
        cut = [(r.component_id, r.action) for r in result.records if r.action in ("dropped", "truncated", "skipped")]
        print(f"  -- {strategy.name:<18} order={order}")
        print(f"     cut/truncated: {cut}")
        print(report(result))
        print()


def run_experiment_2(components: list[ContextComponent]) -> None:
    print("=" * 72)
    print("EXPERIMENT 2 — compression beats truncation on the same budget")
    print(f"  PREDICTION: {PREDICTION_EXP2}")
    tight = ContextBudget(total_tokens=410, reserved_output_tokens=64, safety_margin_tokens=0)

    truncated = allocate(components, tight)
    print(f"  Shrunk budget: {tight.total_tokens} tokens. Truncation path:")
    print(report(truncated))
    policy_rec = next(r for r in truncated.records if r.component_id == "policy-travel-v3")
    print(f"    -> policy action under truncation: {policy_rec.action} "
          f"({policy_rec.tokens_included}/{policy_rec.tokens_original} tokens)")
    print()

    # Compression path: compress the policy BEFORE allocation.
    target = max(60, policy_rec.tokens_included - 10)
    compressed_text = extractive_compress(POLICY_TEXT, max_tokens=target)
    compressed_components = [
        ContextComponent(
            id=c.id, kind=c.kind,
            content=compressed_text if c.id == "policy-travel-v3" else c.content,
            priority=c.priority, trust=c.trust, source=c.source,
        )
        for c in components
    ]
    compressed = allocate(compressed_components, tight)
    print(f"  Compression path (policy pre-compressed to ~{target} tokens):")
    print(report(compressed))
    comp_rec = next(r for r in compressed.records if r.component_id == "policy-travel-v3")
    print(f"    -> policy action under compression: {comp_rec.action} "
          f"({comp_rec.tokens_included}/{comp_rec.tokens_original} tokens)")
    print()
    print("  TASK-CRITICAL FACTS to check in BOTH assembled texts:")
    print("    [ ] '30 days' window   [ ] '68 dollars' per diem   [ ] '2026-09-01' effective")
    print("    [ ] '180 dollars' hotel cap          [ ] 'TRAVEL-3' helpdesk queue")
    print("  Now diff the two paths and complete the survival table (README, table B).")


def main() -> None:
    components = build_bundle()
    for comp in components:
        print(f"  bundle: {comp.id:<24} {comp.kind.value:<12} ~{comp.token_count()} tokens")
    print()
    run_experiment_1(components)
    run_experiment_2(components)
    print("=" * 72)
    print("Deliverables: table A (strategy -> cuts, span evidence), table B")
    print("(truncation vs compression survival), recommendation paragraph.")


if __name__ == "__main__":
    main()
