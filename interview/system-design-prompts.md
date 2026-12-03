# Extra System Design Prompts (Practice Set)

> Five more design prompts beyond the [three walkthroughs](system-design.md), in escalating difficulty. Use the same universal frame and self-score with the same rubric. Time: 40 minutes each.

## P4 — Compliance-sensitive summarizer

"Design a system that summarizes customer support tickets for a compliance team. Tickets contain PII; summaries go to auditors with varying clearance; some tickets are part of active legal holds."

Key moves: sensitivity classification at ingestion; per-clearance summarization depth (progressive disclosure by authority); legal-hold as a governance flag that forbids deletion and gates retrieval; citations down to ticket + line; the eval suite must include a canary-PII category.

## P5 — On-device coding assistant context

"Design context management for a coding assistant that runs partly on-device: small local model for completions, cloud model for hard questions. The repo can be 500MB of code."

Key moves: an effective working set (open files, recent edits, imports graph) not the repo; tiered retrieval (local lexical index, cloud rerank); budget differences between tiers (local model = tiny window); state sync between tiers; privacy boundary as a *routing* rule (sensitive repos never leave device).

## P6 — Multi-tenant document Q&A platform

"Design the context architecture for a product where 200 customer organizations each upload their own documents and query them. Customers must never see each other's data."

Key moves: tenant as the first-class filter (pre-ranking, fail-closed); per-tenant corpus versioning and index lifecycle; cache keys including tenant; golden pairs per tenant category; the [multi-tenant isolation lab project](../projects/advanced/multi-tenant-isolation-lab/README.md) is this prompt's worked skeleton.

## P7 — Agent over user email (high autonomy, high risk)

"Design an agent that reads a user's inbox, drafts replies, files messages, and books meetings. Full access; users expect it to act."

Key moves: this is a permission-design problem before a context problem — irreversible actions require confirmation, and email content is *hostile by default* (injection arrives for free); findings ledger for multi-step reasoning over threads; pinned user preferences as constraints; a full audit trail of every action with its triggering evidence; refusal and "ask the user" as designed states, not failures.

## P8 — Migration: prompt-app to context-engineered system

"A 'prompt app' (one giant template, whole corpus pasted, no evals) has 10k users. Redesign it into a context-engineered system without a big-bang rewrite."

Key moves: strangler pattern by stage — extract retrieval first (measure quality before/after), then selection/budgeting, then evaluation gates; the prompt itself shrinks last; every extraction step ships with its golden suite; the migration's risk register names the quality dips per step and their rollback. This prompt tests whether you can do the discipline under *continuity* constraints — the real world's default.

## Self-scoring note

P4–P8 share the rubric with the walkthroughs; the extra dimensions to watch: P4 (governance depth), P5 (budget asymmetry), P6 (isolation), P7 (permissions-first thinking), P8 (migration safety). If one of these dimensions never appeared in your answer, that's the next study loop.
