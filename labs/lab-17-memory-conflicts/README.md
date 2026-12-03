# Lab 17 — Memory Conflicts, Supersession, and Expiry

> Time: ~40 minutes · Deterministic · Chapter tie-ins: 17, 18
> Success criterion: you can predict which memory record wins a conflict, what the audit log records, and which records a purge removes — before running anything

## Objective

Memory that only stores is a liability: users correct themselves, records age, and access classes vary. This lab makes the three failure modes *mechanical*: **conflict** (two records, same topic, different content), **supersession** (a correction that should retire its predecessor), and **expiry** (TTLs that actually expire). You will run a three-session theater against `memory.py` and reconcile every prediction.

## Setup

```bash
PYTHONPATH=src python labs/lab-17-memory-conflicts/experiment.py
```

The harness scripts three sessions for a fictional employee, Ada, across synthetic dates:

- **Session 1 (2026-11-02):** Ada states her team, her editor preference, and a project constraint.
- **Session 2 (2026-11-16):** Ada transfers teams and *corrects* the project constraint.
- **Session 3 (2026-12-03, today):** someone asks about Ada's team and the old constraint. Meanwhile a stale short-TTL record should have aged out on its own.

## Experiments

**Experiment 1 — the correction theater.** Before running: write down, for each retrieval in session 3, which record you expect to win and why (supersedes? recency? confidence?). Then run. For any miss, find the decision in `memory.py`'s `upsert`/`retrieve` and cite the line of reasoning — the point is that *the winner is a policy, not a coincidence*.

**Experiment 2 — the audit trail.** After session 2, print the store's state (`to_state`). Answer: can you reconstruct, from records alone, *what changed and when*? Which fields make that possible (`created_at`, `updated_at`, `supersedes`)? Delete one record for a made-up user request and confirm the audit event records the reason, not just the fact.

**Experiment 3 — the reaper.** Predict which records `purge_expired(today=session-3 date)` removes and which survive. Then run it. Then write the two-line policy a production system needs: when should a record expire silently, and when must expiry *notify* (e.g., a pinned constraint that silently vanished mid-task)?

## Deliverables

A predictions table (9 rows: 3 retrievals × 3 sessions' state, or your own equivalent) with prediction, observation, and the code-level reason for any miss. Plus the expiry policy paragraph from Experiment 3.

## Definition of success

Every surprise in your table has been traced to a specific decision in `memory.py`, and your expiry paragraph names *both* silent-expiry and notify-on-expiry cases with one concrete example each. If nothing surprised you, tighten the theater: make Ada's correction arrive with *lower* confidence than the original and predict again — that one reliably breaks intuition.
