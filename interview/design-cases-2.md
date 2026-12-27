# System Design Cases II — Six New Prompts with Rubrics

> Six additional design cases beyond the [three walkthroughs](system-design.md) and [five extra prompts](system-design-prompts.md), each with the trade-off table and a solution outline. 40 minutes each, same [universal frame](system-design.md#the-universal-frame-use-this-for-any-design-prompt).

## C1 — Context-aware enterprise assistant

**Prompt:** policy Q&A for 5k employees over 40k governed documents, weekly updates, citations mandatory, department access levels.

**Solution outline (the shapes that score):** manifest-governed corpus (version, access, freshness, owner) → hybrid retrieval (lexical + dense behind the provider interface) with access predicates *pre-ranking* → composite selection with dedup → budgeted assembly (output reserve!) → canonical citation validation → five-category golden suite gating every change. **Trade-offs to name:** reranker latency vs. precision (measure the miss set); semantic cache hit rate vs. governance risk (keys include access + corpus version); long-context dump vs. retrieval (cost, dilution, no access control).

**Rubric highlight:** candidates who put access filtering after ranking fail; candidates who cite the five categories unprompted pass.

## C2 — Secure multi-tenant RAG platform

**Prompt:** 200 customer orgs, each with private documents; zero cross-tenant leakage acceptable; per-tenant freshness SLAs.

**Solution outline:** tenant-aligned shards (shared df statistics leak corpus composition — name this!); tenant in every cache key; per-tenant index lifecycle and version pinning; **tenant golden pairs** (same question, two tenants, two answers — one a refusal) as the regression contract; deletion cascades verified by canary re-query. **Trade-offs:** per-tenant indexes cost resources but isolate statistics; a shared index with tenant filters is cheaper and a leak channel. **Rubric highlight:** the cache-attack test (naive question-keyed cache serving tenant A tenant B's answer) is the answer that separates seniors.

## C3 — Cost-efficient agent skill registry

**Prompt:** 500 skills across teams; agents must select and load cheaply; descriptions come from many authors (some sloppy, some hostile).

**Solution outline:** validated frontmatter at registration (reject malformed, cap description length); budgeted progressive disclosure with loading reports; selection traces; a description review process (supply chain!) plus adversarial description detection; metrics: selection accuracy, token economy, incorrect-activation cost. **Trade-offs:** registry curation vs. open contribution; lazy loading vs. warm caching of hot skills. **Rubric highlight:** naming description-keyword-stuffing as an attack and curated registries as the defense.

## C4 — Evaluation pipeline for contextual AI

**Prompt:** CI-grade evaluation for a RAG system: every PR runs it; model calls are expensive; flakiness is unacceptable.

**Solution outline:** layered determinism — component tests offline (retrieval metrics against fixed judgments: P@K, R@K, MRR, nDCG), answer-level golden cases through the deterministic responder, and a *separate, scheduled* live-model tier with versioned prompts/corpus (never in PR CI); category-level reporting (five categories) as the gate; ablation harness for any quality-affecting change; leakage-refusing splits for any optimization. **Trade-offs:** deterministic coverage vs. live-model reality (name it: determinism tests the *context system*, live tier tests model behavior); cost of evals vs. cost of regressions. **Rubric highlight:** "green suite that has never failed is unproven" — the suite must bite.

## C5 — High-scale hybrid retrieval service

**Prompt:** 50M documents, 200 queries/sec, p99 under 300ms, hourly freshness, dense+lexical hybrid.

**Solution outline:** versioned index with atomic swap (cache keys carry index version); sharded scatter/gather with global merge — and the honest note that per-shard df drifts scores (or global statistics); ANN for the dense side with a recall/latency dial, exact scan below a size threshold; degradation ladder: shed dense → lexical-only → fail loud; per-shard failure visible in every response. **Trade-offs:** index size vs. latency; approximate vs. exact (measured recall target); freshness SLA vs. rebuild cost. **Rubric highlight:** anyone who claims sharded top-k is *identical* to unsharded hasn't met the statistics problem.

## C6 — Agent that survives context resets

**Prompt:** a long-running agent loses its context window (crash, rotation, budget) mid-task and must resume without re-doing completed work.

**Solution outline:** checkpoints after every step (findings ledger + draft + plan position — the state that lets resume recompute only the interrupted step); the ledger as structured claim/source/confidence records, not transcripts; pinned brief re-injected at every resume; idempotent steps where side effects exist; drift check on resume ("is the ledger still serving the brief?"); memory with TTLs for cross-session facts. **Trade-offs:** checkpoint cost per step vs. re-execution cost; ledger summaries vs. full evidence (pinned facts survive; measure category-level). **Rubric highlight:** "resume recomputes exactly the interrupted step" — candidates who restart the whole task fail the point.

## How to drill these

Same as the originals: 40 minutes, six sections, rubric self-score. Grade yourself hardest on C2 (isolation) and C5 (statistics drift) — they contain the traps that sound fine until you say them out loud.
