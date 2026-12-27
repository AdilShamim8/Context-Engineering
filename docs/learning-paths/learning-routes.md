# Learning Routes — Beginner, Intermediate, Advanced

> Three routes through the same curriculum. Pick by where you are, not by ambition: the beginner route builds the mental model; intermediate builds the systems; advanced optimizes, scales, and secures them. Every route ends in the [mock interview](../../interview/mock-interview.md) — it tells you which route you actually need next.

## Route 1 — Beginner: understand and build a basic context pipeline

**Goal:** you can explain what context engineering is, run the pipeline, and build a small context system yourself. **Time:** ~2–3 weeks at 1 hour/day.

1. **Orientation (Ch. 0.1–0.3)** + Lab 00 — the thesis seen, not told.
2. **Foundations (Ch. 1–4)** + `cli budget` / `cli inspect` — vocabulary, tokens, diagnosis.
3. **The pipeline (Ch. 5–10, 12–13)** — corpus → chunking → retrieval → selection → budgeting → assembly as one story.
4. **Build:** [Context Budget Explorer](../../projects/beginner/context-budget-explorer/README.md) and [Context Inspector](../../projects/beginner/context-inspector/README.md).
5. **Check:** [glossary quiz](../../interview/glossary-quiz.md) at 50+/60 clean; mock rounds 1–2.

**Done when:** you can predict what `cli budget` will drop and *why*, and explain the assembled request's structure from memory.

## Route 2 — Intermediate: implement retrieval, skills, memory, and evals

**Goal:** you can implement and evaluate the subsystems. **Time:** ~5–6 weeks at 1 hour/day. **Assumes Route 1.**

1. **Retrieval deep-dive (Ch. 7–9)** + [Lab 07](../../labs/lab-07-chunking-and-retrieval/README.md) + the [retrieval metrics lab](../../labs/lab-retrieval-metrics/README.md) — BM25, hybrid, metrics with fixed judgments.
2. **Construction (Ch. 11–16)** + [Lab 13](../../labs/lab-13-ordering-and-compression/README.md) — selection, compression, caching under pressure.
3. **Memory & state (Ch. 17–19)** + [Lab 17](../../labs/lab-17-memory-conflicts/README.md).
4. **Security (Ch. 24–26)** + [Lab 24](../../labs/lab-24-security-screening/README.md) — and the [failure laboratory](../../labs/lab-failure-laboratory/README.md) end to end.
5. **Evaluation (Ch. 27–28)** + [Lab 27](../../labs/lab-27-golden-suite/README.md) — write cases that bite; run an ablation.
6. **Build:** [Retrieval & Assembly Engine](../../projects/intermediate/retrieval-assembly-engine/README.md) or [Conversation & Memory Manager](../../projects/intermediate/conversation-memory-manager/README.md).
7. **Check:** mock rounds 1–3; [question pool](../../interview/question-pool.md) at 45+/60.

**Done when:** your project's behavior is pinned by a golden suite you wrote, and you can defend every number.

## Route 3 — Advanced: optimize, scale, and secure

**Goal:** you make context systems better *with evidence*, and you know their scaled architecture. **Time:** ~6–8 weeks. **Assumes Route 2.**

1. **Agents (Ch. 20–23)** + the orchestrator; [skills system](../../skills/retrieve-evidence/SKILL.md) — read the registry code, then the [skills Q&A](../../interview/qa-agent-skills.md).
2. **Production (Ch. 30–33)** + [sharded retrieval lab](../../labs/lab-sharded-retrieval/README.md) — degradation, cost, statistics drift.
3. **DSPy track:** [advanced chapter(../advanced-tracks/dspy.md) → run the offline experiment → [optimization Q&A](../../interview/qa-dspy-optimization.md).
4. **Capstone (Ch. 34–39)** — the knowledge assistant, then [your own domain](../../projects/capstone/knowledge-assistant/README.md).
5. **Check:** full mock; [design cases II](../../interview/design-cases-2.md) under time; the [take-home guide](../../interview/take-home-guide.md) dry run.

**Done when:** the capstone defense — any question resolves to an artifact in seconds.

## Switching routes

The mock's failing rounds are the signpost: vocabulary misses → Route 1's chapters; implementation fumbles → Route 2's labs; design-trade-off gaps → Route 3's cases. Re-routing is progress, not failure.
