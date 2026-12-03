# Scenario Bank — Memory, History, and Agents

> Ten scenarios on the stateful side of the discipline. The [memory/agents cheatsheet](../cheatsheets/memory-agents.md) and Chapters 17–22 are the references.

1. **"The assistant keeps recommending a tool the user hated three weeks ago."** Move: preference memory with supersession — the correction must outrank the original *structurally* (Lab 17's lesson: lexical ranking won't do it); flag the conflict, don't average it. Follow-up: "Why not just delete the old record?" — audit trail; supersede with a pointer, deletion is for rights requests.

2. **"Long sessions drift: the agent forgets the original task."** Move: the brief is pinned and re-injected verbatim every step; drift checks compare each step's output against it; on drift, interrupt and re-plan. Follow-up: "What's the cost of pinning?" — tokens every step; that's the price of not drifting, and it's small against the cost of step 25 being wrong.

3. **"Your agent re-reads the same document across steps."** Move: working-set state (already-retrieved list), ledger dedup, per-source step budgets; the symptom is a missing carry-forward policy. Follow-up: "What else does a carry-forward policy need?" — explicit rules: brief always, draft current, findings summarized + expandable, old tool outputs dropped.

4. **"Summaries of early research steps lose the key numbers."** Move: pinned-fact compression (numbers/names survive by construction) plus ledger audit against originals; measure summary recall on the golden tasks. Follow-up: "When is summarization simply wrong?" — evidence you must quote verbatim: extract, don't summarize.

5. **"A user asks 'what do you remember about me?' and you can't answer precisely."** Move: the memory system is unauditable — fix by design: enumerated records with sources/dates, read-path transparency; if you can't print it, you can't honor deletion requests either. Follow-up: "What's the deletion story?" — cascade to caches and indexes, verified by canary re-query.

6. **"Two sub-agents (researcher, writer) keep miscoordinating."** Move: the handoff is a contract — schema (claims + citations + confidence), not prose; the writer treats anything outside the contract as absent. Follow-up: "When would you merge them back?" — when the isolation buys nothing (same tools, same data) and handoff loss dominates.

7. **"Memory retrieval returns someone else's preference."** Move: cardinal sin analysis — access-filtered retrieval keys on the user; if it happened, the filter is missing or keyed wrong; test with two-user pairs (the authorization-pair pattern applied to memory). Follow-up: "How would you have caught it in CI?" — a two-user memory isolation test, exactly like tenant isolation.

8. **"The user corrects a constraint mid-task; later steps use the old one."** Move: corrections are state transitions — supersede + re-pin; constraints live in the pinned block, not in history hoping to survive windowing. Follow-up: "Where does the corrected constraint physically live?" — re-injected each request (history.py pattern); if it lives only in turn 4, it's already lost.

9. **"Your 30-step workflow can't survive a rate-limit interruption."** Move: checkpoint after each step (ledger + draft + plan position); resume recomputes only the interrupted step; idempotent steps where possible. Follow-up: "What's IN the checkpoint and what's NOT?" — state needed to continue, never the full transcript (that's what the ledger compresses).

10. **"Product wants the assistant to 'remember everything, users love it.'"** Move: memory is a liability surface — every stored fact is a staleness, privacy, and poisoning risk; store what's used, classify sensitivity at write, TTL per class. Follow-up: "How do you sell restraint?" — "Memory that's wrong is worse than no memory: we remember what we can keep correct and current, and we can prove both."

**Drill:** answer three with the mechanism named (supersede, pin, checkpoint, contract) — stateful-systems interviews grade vocabulary precision.
