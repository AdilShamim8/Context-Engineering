#!/usr/bin/env python3
"""Lab 17 — Memory Conflicts, Supersession, and Expiry (runnable harness).

Companion to labs/lab-17-memory-conflicts/README.md. Runs the three-session
Ada theater against a fresh MemoryStore and prints state, retrieval results,
conflicts, and purge outcomes. Prediction-first: fill in the PREDICTION_
constants BEFORE running.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-17-memory-conflicts/experiment.py
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first (edit me!) ------------------------------------------
PREDICTION_TEAM = "session 3 asks Ada's team; the winner will be: <predict>"
PREDICTION_CONSTRAINT = "session 3 asks the old constraint; expect: <predict>"
PREDICTION_PURGE = "purge_expired at session 3 will remove: <predict>"
# ---------------------------------------------------------------------------

if __package__ in (None, ""):
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.memory import MemoryRecord, MemoryStore  # noqa: E402


def session_1(store: MemoryStore) -> None:
    print("SESSION 1 (2026-11-02) — Ada's initial facts")
    records = [
        MemoryRecord(
            record_id="ada-team",
            content="Ada works on the platform infrastructure team",
            kind="fact",
            created_at="2026-11-02",
            updated_at="2026-11-02",
        ),
        MemoryRecord(
            record_id="ada-editor",
            content="Ada prefers the vim editor with tabs for indentation",
            kind="preference",
            created_at="2026-11-02",
            updated_at="2026-11-02",
        ),
        MemoryRecord(
            record_id="ada-hotfix-constraint",
            content="Hotfix deploys require two reviewers until 2026-11-20",
            kind="task_note",
            created_at="2026-11-02",
            updated_at="2026-11-02",
            ttl_days=18,
        ),
    ]
    for record in records:
        result = store.upsert(record)
        conflicts = store.detect_conflicts(record)
        print(f"  upsert {record.record_id:<24} -> {result}")
        if conflicts:
            print(f"      conflicts detected: {conflicts}")


def session_2(store: MemoryStore) -> None:
    print("SESSION 2 (2026-11-16) — the correction")
    corrections = [
        MemoryRecord(
            record_id="ada-team-v2",
            content="Ada transferred to the developer productivity team",
            kind="fact",
            created_at="2026-11-16",
            updated_at="2026-11-16",
            supersedes="ada-team",
        ),
        MemoryRecord(
            record_id="ada-hotfix-constraint-v2",
            content="Hotfix deploys require one reviewer plus a smoke test",
            kind="task_note",
            created_at="2026-11-16",
            updated_at="2026-11-16",
            supersedes="ada-hotfix-constraint",
        ),
    ]
    for record in corrections:
        conflicts = store.detect_conflicts(record)
        result = store.upsert(record)
        print(f"  upsert {record.record_id:<32} -> {result}")
        if conflicts:
            print(f"      conflicts flagged: {[c.get('record_id') for c in conflicts]}")


def session_3(store: MemoryStore) -> None:
    print("SESSION 3 (2026-12-03, today) — retrieval under pressure")
    print(f"  PREDICTION (team):        {PREDICTION_TEAM}")
    print(f"  PREDICTION (constraint):  {PREDICTION_CONSTRAINT}")
    for query in ("What team does Ada work on?",
                  "How many reviewers do hotfix deploys need?",
                  "What editor does Ada prefer?"):
        hits = store.retrieve(query, k=3)
        print(f"  Q: {query}")
        for h in hits:
            content = h.content if hasattr(h, "content") else h.get("content")
            rid = h.record_id if hasattr(h, "record_id") else h.get("record_id")
            print(f"      hit: {rid:<32} {content}")
        if not hits:
            print("      (no hits)")


def experiment_2_audit(store: MemoryStore) -> None:
    print("=" * 72)
    print("EXPERIMENT 2 — the audit trail")
    state = store.to_state()
    records = state.get("records", state) if isinstance(state, dict) else state
    try:
        items = records.items() if isinstance(records, dict) else enumerate(records)
        for key, rec in items:
            print(f"  {key}: {rec}")
    except Exception:
        print(f"  (raw state: {state})")
    print("  TASK: can you reconstruct what changed and when, from fields alone?")
    print("        Which fields did the work? (created_at / updated_at / supersedes)")
    deleted = store.delete("ada-editor", reason="user request: preference removed")
    print(f"  delete('ada-editor', reason='user request') -> {deleted}")
    print("  TASK: confirm the audit event records the REASON, not just the fact.")


def experiment_3_reaper(store: MemoryStore) -> None:
    print("=" * 72)
    print("EXPERIMENT 3 — the reaper (TTL expiry)")
    print(f"  PREDICTION: {PREDICTION_PURGE}")
    purged = store.purge_expired()
    print(f"  purge_expired() removed: {[p if isinstance(p, str) else getattr(p, 'record_id', p) for p in purged]}")
    remaining = store.to_state()
    records = remaining.get("records", remaining) if isinstance(remaining, dict) else remaining
    try:
        keys = list(records.keys()) if isinstance(records, dict) else [getattr(r, 'record_id', i) for i, r in enumerate(records)]
        print(f"  records surviving the purge: {keys}")
    except Exception:
        print(f"  (raw state: {remaining})")
    print("  TASK: write the two-line expiry policy — when does a record expire")
    print("        silently, and when must expiry NOTIFY (constraint vanished mid-task?)")


def main() -> None:
    store = MemoryStore()
    print("=" * 72)
    session_1(store)
    print()
    session_2(store)
    print()
    session_3(store)
    print()
    experiment_2_audit(store)
    print()
    experiment_3_reaper(store)
    print("=" * 72)
    print("Deliverable: predictions table + the expiry policy paragraph.")
    print("If nothing surprised you: re-run with the correction's confidence")
    print("LOWER than the original (confidence=0.6) and predict again.")


if __name__ == "__main__":
    main()
