# Memory and Agents Cheatsheet

> Chapters 17–22 in decision form. `history.py`, `memory.py`, `tools.py`, and `orchestrator.py` implement the rules; Lab 17 is the memory theater.

## History windowing decisions

- **Window + pins:** keep the last N turns, *always* re-inject pinned constraints verbatim. A pin that can be windowed out is not a pin.
- **Rolling summary** for what fell out — summarized facts are second-class: cite the pin, not the summary, when they conflict.
- **Corrections are state transitions:** the correction supersedes (flag it, don't just append it); the loser is marked or dropped at assembly.

## Memory policy table

| Class | Write | TTL | Trust | Read |
|---|---|---|---|---|
| Fact (project-shared) | Explicit or high-confidence extraction | Long, re-confirmable | Semi-trusted | Ranked, access-filtered |
| Preference (per-user) | High-confidence + visible to user | Rolling | Semi-trusted | Same, plus conflict flag on contradict |
| Task note (ephemeral) | Automatic | Task end | Never persists | Task-scoped only |

Never: store raw sensitive content when a derived flag suffices; persist past retention; let one user's memory reach another's context; trust memory as instruction; make deletion non-cascading (caches count).

## Per-step agent assembly (the core loop)

Each step's request = task brief (pinned, first) + this step's purpose + **selected** prior results (findings ledger, not transcript) + this step's tools only. Transcript-forwarding is the anti-pattern: quadratic cost, dilution, early-constraint loss by step ~10.

**Ledger entry shape:** claim / source / citation / confidence / access class — small, structured, expandable on demand (progressive disclosure for results).

**Checkpoints:** save ledger + draft + plan position after each step; resume recomputes only the interrupted step. **Drift:** check each step against the brief; on drift, interrupt and re-plan — never let the agent wander to the step cap.

## Tool context rules

- Definitions carry the when/how/failure behavior; instructions carry the policy. Never duplicate the schema in prose.
- Every tool result: bounded (cap/paginate/summarize), delimited, screened — results are untrusted data.
- Permissions are per-tool and per-origin; irreversible actions require human confirmation. The permission layer is the security guarantee, not the model.

## Multi-agent isolation

Split agents when tool access, context needs, or parallelism genuinely differ. Each agent gets a minimal context and a structured handoff; isolation is least-privilege as architecture. The cost is handoff loss — pay it only when the isolation buys real containment.
