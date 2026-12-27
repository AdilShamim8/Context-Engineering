# Project — Skill-Based Context Agent (Advanced)

> Tier: Advanced · Prerequisites: Parts V–VI + the [skills system](../../../src/context_engineering/skills.py) · Builds on: `skills.py`, `orchestrator.py`, `tools.py` · Upgrade Phase 10, Project 4

## Problem statement

Build an agent whose *domain knowledge* arrives progressively: it discovers the six shipped skills, selects the right one for a task, loads its instructions within a token budget, pulls references only when needed — and checkpoints so it survives a context reset mid-task. The registry is read-only and offline; the agent is a *consumer* of skills, never an executor of skill scripts.

## Architecture

```text
task → skill selection (traced, budgeted) → load instructions
     → [tool calls through the permission-checked registry]
     → findings ledger (claim/source/confidence per step)
     → checkpoint after each step (ledger + draft + plan position)
     → resume recomputes exactly the interrupted step
```

## The system to build

1. **Selection with traces:** `select_skills(task, discover_skills(root))` — record the ranked candidates and matched terms for every decision; selection you can't explain is selection you can't debug.
2. **Budgeted loading:** `load_instructions(meta, budget)` and `load_reference(...)` with the host `allowed` predicate — measure the token economy (descriptions-only vs. full load; that ratio is the progressive-disclosure win, quantified).
3. **The workflow:** a three-step task (e.g. diagnose a stale answer → retrieve evidence → write the evaluation note), each step's context assembled fresh: pinned brief + step purpose + ledger + the selected skill's instructions.
4. **Checkpoint and resume:** after each step, save (ledger, draft, plan position). Kill the agent after step 2; resume must complete step 3 without recomputing steps 1–2 — and the drift check confirms the ledger still serves the brief.
5. **Evaluation:** selection accuracy over a ten-task fixture set (right skill chosen?), token economy per task, incorrect-activation cost (a wrongly-loaded skill's budget waste, measured).

## Deliverables

The agent (composition over the library, ~200 lines), the checkpoint/resume demonstration script, and the three-metric evaluation report with the selection traces attached.

## Security and reliability trade-offs

Skills are data: no script execution (the registry has no run API — keep it that way in your agent); references confined per-skill; host authorization on every load. Checkpoints trade per-step cost for resumability — the price of starting over is the alternative. Selection is a supply-chain surface: your agent should log WHICH skills it considered, so a malicious description would at least be visible in review.

## Evaluation

Success: 10/10 selection on the fixture set with traces; resume completes from checkpoint in one step; token economy reported honestly (including when progressive disclosure didn't help — short instructions load whole anyway).

## Extension exercises

1. Add a second skills root with one *malicious* skill (keyword-stuffed description) and show your selection trace exposes the attempt.
2. Make the agent budget-aware across steps: total-task token ceiling with per-step allowances and a fail-loud overrun report.
