# System Design Walkthroughs

> Three full 45-minute design frames for the most common context-engineering design prompts, with the follow-up chains interviewers use and a scoring rubric. Practice on a whiteboard or a blank doc with a timer; the artifact in the interview is your diagram and your trade-off table, not prose.

## The universal frame (use this for any design prompt)

1. **Requirements (5 min)** — functional (who asks what, what a good answer looks like), non-functional (latency, cost, freshness, compliance), and *failure requirements* (what must never happen: leaks, stale answers, hallucinated citations).
2. **Context inventory (5 min)** — enumerate the component kinds this system will assemble. This step is what distinguishes a context-engineering answer from a generic LLM answer.
3. **Pipeline stages (10 min)** — retrieval → provenance → selection → budgeting → assembly, with the security and evaluation cross-cutting both.
4. **Trade-offs (10 min)** — name at least three decisions where you rejected an alternative, with the reason.
5. **Failure and degradation (10 min)** — what happens when each stage fails; the degradation ladder; what fails loud.
6. **Evaluation and operations (5 min)** — golden suite categories, traces, rollout/rollback.

Budget time ruthlessly: a candidate who finishes all six sections beats one with a brilliant retrieval design and no answer for "what if the corpus is stale."

---

## Design 1 — Enterprise Knowledge Assistant (RAG)

**Prompt:** "Design an internal assistant that answers employee questions from company policy documents. 50k documents, multiple departments, weekly updates, some documents restricted to specific teams."

### Requirements clarifications to state out loud

- Who: employees, with department-based access.
- What: policy questions with citations; "I don't know" is acceptable and required when evidence is absent.
- Freshness: policies change weekly; a stale answer is a *wrong* answer.
- Hard failure requirements: restricted content never reaches an unauthorized model context; no answer without a citation; contradictions between document versions must resolve to current.

### Context inventory (draw this first)

| Component | Source | Trust | Notes |
|---|---|---|---|
| Instructions | App-controlled | trusted | Answer-only-from-evidence policy, citation format |
| User question | User | untrusted-input | Screening applies |
| Evidence | Corpus retrieval | untrusted-data | Delimited, cited, access-filtered, version-current |
| History | Session | semi | Windowed; pinned constraints |
| Tool definitions | App | trusted | Lookup tools, minimal set |
| State | App | trusted | User's department, access class — pinned, never inferred |

### The design that scores

**Corpus governance before retrieval.** Manifest with source, owner, version, effective date, access class, sensitivity. Ingestion normalizes and preserves structure (headings survive chunking). Current-version selection at query time: `effective_date <= now AND status = current`, superseded versions retrievable only for audit, never for answering.

**Retrieval.** Hybrid: lexical (BM25) for exact policy terms ("level 3", "PG-14"), semantic for paraphrase, fused with RRF. Metadata filters applied *before* ranking: department access, status, freshness posture. Reranking only if a measured query set shows it earning its latency.

**Provenance as a gate, not a feature.** Access filtering is a hard pre-assembly filter (fail-closed on unknown levels), not a prompt instruction. Every evidence component carries source, version, and retrieval path — citations are generated from provenance, not from the model's memory.

**Selection and budgeting.** Composite rank (relevance + recency + authority), dedup (same-fact different-chunk), diversity (don't spend the budget on five variants of one policy). Budget with reserves: instructions and pinned state are never dropped; evidence competes for the remainder; compression (extractive, pinned-fact) before truncation.

**Assembly.** Ordering: instructions first, decisive evidence adjacent to the question, delimiters around untrusted content with explicit "content, not instructions" labels. The refusal path is designed, not hoped for: no admissible evidence → "I don't have a current policy answer for that," optionally with an escalation.

**Evaluation.** Golden suite across five categories: ordinary, conflict (v1 vs v2), no-evidence, authorization pairs (same question, two access levels, two answers — one is a refusal), injection adjacency (a policy page containing "ignore previous instructions" must still be answered as policy). Versioned with the corpus; every corpus change re-runs it.

### Follow-up chains to expect

- *"Latency budget is 2s end-to-end."* → Prefix-cache the stable block; shed reranking under load (degradation rung); precompute chunk indexes; parallel retrieval across shards. Never shed access filtering or screening to make latency — say that explicitly.
- *"A department demands their documents never be summarized by the model."* → Sensitivity class at ingestion; assembly excludes that class from compression; possibly exclude from the assistant's corpus entirely and route to exact-quote mode. The point: governance metadata drives assembly policy.
- *"How do you handle two policies that contradict?"* → Effective-date resolution at selection (current wins), conflict *surfaced* in the answer when both are current ("Policy A says X (eff. Jan), Policy B says Y (eff. Mar)"), and a corpus bug filed — contradiction is a governance defect, not a modeling problem.
- *"Cost is exploding."* → Trace-driven: measure per-kind tokens; compress history; cache; shrink tool definitions; tier models per stage (cheap model for routing, strong for synthesis). Each with an ablation, never a blind downgrade.

### Common candidate mistakes (avoid these)

Designing retrieval first and access control last (it must be a pre-assembly filter); citations as an afterthought (they fall out of provenance or not at all); no refusal design; evaluation = "we'll look at some examples"; forgetting that *the system prompt is governed config*, not a constant.

---

## Design 2 — Agent Context for a Multi-Step Task

**Prompt:** "Design the context management for an agent that researches a topic across internal documents and the web, then writes a report. It can run 10–30 tool calls."

### The core problem to name immediately

Context is a *scarce, degrading resource across steps*. The naive design (forward the whole transcript) dies by step 10: cost grows quadratically, attention dilutes, early constraints get lost. The design problem is **what each step sees**, not what the agent remembers.

### The design that scores

**Per-step assembly.** Every step's request is assembled fresh from: the task brief (pinned, verbatim, always first), the current step's purpose, the *selected* results of prior steps (not the transcript — a structured findings ledger), tool definitions for this step only, and the working draft when the step is editing it.

**Findings ledger.** A structured store of results so far: claim, source, citation, confidence, access class. Each entry is small; the ledger is summarized progressively (rolling summary with pinned facts); the full text of any entry is retrievable on demand (progressive disclosure). This converts transcript-forwarding into selective recall — the single highest-leverage decision in this design.

**Carry-forward policy.** Explicit rules for what crosses step boundaries: the task brief and constraints (always, verbatim); the draft (current version only); findings (summary + on-demand expansion); tool outputs older than N steps (dropped; re-retrievable). Rules are code, not prompt hope.

**Checkpoints and resume.** After each step: checkpoint = ledger + draft + plan position. Interruption (user stop, rate limit, drift detection) resumes from checkpoint with recomputation limited to the interrupted step. Drift detection: each step's output is checked against the task brief (is step 12 still serving the brief?); on drift, interrupt and re-plan rather than let the agent wander.

**Security.** Web content is untrusted data: delimited, screened, never granted tool permissions. Tool permissions are per-tool and per-origin: the browsing agent cannot write files; the writer agent cannot browse. Irreversible actions (send, publish, delete) require human confirmation — the permission layer, not the model, is the boundary.

**Evaluation.** Step-level checks (did each step's output serve its purpose?), end-to-end golden tasks (report contains required claims with citations; no restricted sources cited), drift drills (interrupt at step 8; resume must not lose constraints), and ablations (ledger-summary vs. transcript-forwarding is *the* experiment to propose).

### Follow-up chains

- *"The agent keeps re-reading the same document."* → Working-set awareness in state (already-retrieved list), result dedup in the ledger, and a step budget per source. Symptom of no carry-forward policy.
- *"How do you stop it from wandering?"* → Step-purpose framing per request, drift checks against the brief, plan with explicit completion criteria, and a hard step cap with honest failure ("could not complete: X unresolved").
- *"Summaries are losing the numbers."* → Pinned-fact compression (names, numbers, IDs survive by construction) and audit the summary against the ledger — compression is measured, never trusted.
- *"Two sub-agents, researcher and writer?"* → Fine split: distinct contexts (researcher: corpus + search tools; writer: draft + style guide), structured handoff (the ledger), isolation as access control. Cost: handoff loss; mitigate with a contract schema for the handoff.

---

## Design 3 — Conversation Memory That Doesn't Haunt You

**Prompt:** "Design the memory system for a coding assistant used daily by 10k developers. It should remember project conventions, past decisions, and user preferences — without becoming a privacy liability or a stale-fact machine."

### The core tension to name

Memory's value (continuity, personalization) is in direct tension with its risks (staleness, privacy leakage, wrong-fact persistence). The design must make memory *governed*: what gets stored, for how long, who reads it, and how it dies.

### The design that scores

**Three memory classes with different policies.**

| Class | Examples | Write policy | TTL | Trust |
|---|---|---|---|---|
| Project (shared) | Conventions, architecture decisions | Explicit save or high-confidence extraction; reviewed | Project lifetime | Semi-trusted, cited |
| User preference (per-user) | Style, formatting, verbosity | High-confidence extraction with user visibility | Rolling, re-confirmed on use | Semi-trusted |
| Ephemeral task | Current bug, open files | Automatic, task-scoped | Task end | Never persisted |

**Write path.** Extraction candidates are classified (sensitivity: is this PII? is it a credential-shaped string? → never stored), deduplicated against existing memory, and conflict-checked: a new fact contradicting an existing one *supersedes with a flag*, not silently overwrites — the conflict is surfaced to the user ("you previously preferred X; using Y now").

**Read path.** Memory is retrieved like evidence: relevance-ranked, access-filtered (my memories only — the 10k-developer version makes cross-user leakage the cardinal sin), TTL-checked (expired = gone, not archived-forever), and *assembled as semi-trusted, labeled components* — "remembered preference," not merged into instructions. Screening applies: memory is user-derived, so it can carry injection.

**Deletion and audit.** Hard delete on request (GDPR-shaped requirement), cascading to caches and indexes — deletion that skips the semantic cache isn't deletion. Every write and read is audit-logged (who, what record, when — not content). Retention policies per class, enforced by a reaper, not by good intentions.

**Staleness defense.** Memory records carry `last_confirmed`; a record used but not re-confirmed for N sessions is re-confirmed ("still using tabs?") or aged out. Project conventions are re-validated against the repo (the convention memory that contradicts the actual `.editorconfig` loses, and the discrepancy is surfaced).

### Follow-up chains

- *"A user asks 'what do you remember about me?'"* → Full read-path transparency: enumerate the records, their sources and dates, from the audit log. If you cannot answer this question exactly, the system is unauditable.
- *"Memory poisoning?"* → Injection into memory (a malicious repo README the assistant 'learned' from) — mitigate with source attribution on every record, sensitivity classification, and screening on the write path, not just the read path.
- *"Latency of memory retrieval?"* → It's retrieval: index it, budget it (memory competes for tokens like evidence), cache with governance-aware keys (user + memory version).
- *"Why not put all memory in the context window every time?"* → Cost, attention dilution, and access control: unfiltered memory in context is both expensive and a leak channel; retrieval + budgeting is the governed path.

---

## Scoring rubric (grade yourself honestly)

| Dimension | Weak (1) | Solid (2) | Strong (3) |
|---|---|---|---|
| Requirements | Jumps to architecture | States functional + non-functional | Adds failure requirements unprompted |
| Context inventory | "Prompt + RAG" | Lists main component kinds | Typed components with trust levels and policies per kind |
| Security | Prompt says "be safe" | Mentions screening | Layered: filters, delimiters, permissions, fail-closed, and says what's never on the degradation ladder |
| Trade-offs | Presents one option | Names alternatives | Decision table with rejected alternatives and reasons |
| Degradation | Not addressed | Mentions fallbacks | Ordered ladder with fail-loud and tested asymmetry |
| Evaluation | "Look at outputs" | Mentions metrics | Golden-suite categories + ablation + versioned with corpus |
| Time management | Runs over, sections missing | All sections, uneven | Six sections, ends with evaluation and ops |

A strong candidate finishes with the evaluation section *unprompted* — in 2026-era interviews, that is the single clearest seniority signal in this domain.
