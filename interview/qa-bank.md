# Concept Q&A Bank

> 100+ questions with model answers, organized by curriculum part. Each answer follows the same shape: **definition → mechanism → trade-off → failure mode → how to verify**. Interviewers reward the decision procedure, not the tool name.

Format legend: **Q** = question, **A** = model answer, 🔍 = demonstrate live from this repo, 📖 = chapter for depth.

---

## Part I — Foundations

### Q1. What is context engineering, and how does it differ from prompt engineering?

**A.** Context engineering is the systematic design of *everything a model sees at inference time*: instructions, conversation history, retrieved evidence, memory, tool definitions, tool results, and application state — plus the selection, budgeting, ordering, compression, trust, and evaluation machinery around them. Prompt engineering is one component of that: the instruction layer. The distinction matters operationally: a prompt engineer improves a template; a context engineer might instead fix staleness by adding a freshness filter to retrieval, or fix hallucination by adding provenance requirements to selection. In this repo, `assembly.py` literally assembles a request from typed components (`context.py`), of which the instruction is just one `ComponentKind`. 📖 Ch. 1

### Q2. Why isn't a bigger context window a complete solution?

**A.** Four reasons. **Cost and latency:** attention and prefill costs grow with input size; a 400k-token request is slower and more expensive per call even when the model could technically process it. **Quality degradation:** models exhibit attention dilution and "lost in the middle" position effects — relevant facts buried in a long context can be effectively ignored. **Noise:** more context often means more distractors; retrieval quality, not window size, determines relevance. **Responsibility:** a huge window lets you procrastinate on the hard decisions (what does the model actually *need*?) that context engineering exists to make. The right posture: budget as if the window were small, then enjoy the headroom. 🔍 `cli.py budget` shows allocation under pressure. 📖 Ch. 2

### Q3. What are the component kinds of a context, and why classify them?

**A.** A useful taxonomy: instruction, user input, history, evidence, memory, tool definition, tool result, state, derived. Classification earns its keep because *policies attach to kinds*: untrusted evidence gets delimiters and screening (security), evidence gets citations (provenance), tool results get output bounds (reliability), history gets windowing and pinning (memory). A flat bag of strings cannot express those policies; typed components can. 🔍 `context.py` defines `ComponentKind`; `inspect` prints each component's fate. 📖 Ch. 3

### Q4. Walk through your diagnostic process when answers are wrong. How do you know it's a context problem?

**A.** I use elimination with cheap tests first. (1) **Reproduce** and capture the exact assembled request — you cannot debug what you cannot see. (2) **Distinguish the layers:** is the instruction unclear (prompt), is evidence missing/stale/contradictory (context), is the model capable (model), is the surrounding app logic wrong (application), is the test itself wrong (evaluation)? (3) **Swap tests:** replace retrieved evidence with gold evidence — if the answer fixes, retrieval is the problem, not the model. Remove components — if answers improve, selection is polluting. (4) **Trace stage-by-stage** through the pipeline to find where the right information died. The key discipline: the assembled request is the ground truth of what the model did wrong, not the user's question. 🔍 `inspect --show-context --show-trace`. 📖 Ch. 4

### Q5. What is a token, and why do engineers need to estimate, not count characters?

**A.** A token is the atomic unit a tokenizer maps text into — often a common word piece, subword, or punctuation run, roughly 3–4 characters of English on average but highly variable (code and non-English text differ). Budgets, costs, and window limits are denominated in tokens, so every budget decision needs token estimates. Exact tokenizers differ per model and version, so production systems either call the exact tokenizer or use calibrated estimators with known error bars. This repo's `tokens.py` is a heuristic estimator with documented assumptions; the chapter shows when heuristics are good enough (planning, budgets) and when they are not (billing, hard cutoffs). 📖 Ch. 2

### Q6. Give three context failure modes and one sentence each on mitigation.

**A.** **Staleness** — the model answers from an outdated policy version; mitigate with version-aware retrieval and freshness postures. **Distractor pollution** — retrieval returns many lookalike documents and the wrong one wins; mitigate with reranking, stricter selection thresholds, and ablations that prove it. **Lost in the middle** — a correct document is buried at position 40; mitigate with ordering strategies that put critical content first/last and compress the rest. 📖 Ch. 4

---

## Part II — Knowledge, Ingestion, and Retrieval

### Q7. What makes a corpus "governed," and why does governance beat volume?

**A.** A governed corpus has: named sources with authority levels, versioning with effective dates, access classes enforced *before* assembly, metadata (owner, freshness posture, sensitivity), and a manifest that makes all of this machine-checkable. Governance beats volume because retrieval can only be as trustworthy as the corpus: 10,000 ungoverned documents produce confident, well-formed, wrong answers, while a governed corpus produces answers you can cite and audit. This repo's Nimbus corpus ships a manifest, and `corpus.py` fails closed on missing fields. 🔍 `datasets/synthetic/corpus/manifest.json`. 📖 Ch. 5

### Q8. Explain chunking trade-offs: size, overlap, and boundaries.

**A.** **Size:** small chunks retrieve precisely but fragment context (a policy split across chunks answers nothing); large chunks preserve coherence but introduce noise and cost. **Overlap:** mitigates boundary loss (a sentence cut in half) at the price of duplicate storage and retrieval redundancy. **Boundaries:** the strongest lever — structure-aware chunking (split on headings, sections, paragraphs) beats fixed-size windows because semantic units survive. The interview-grade point: chunking is a retrieval decision *and* an assembly decision; chunks that retrieve well may still need their neighbors assembled for coherence. 🔍 `chunking.py`; Lab 07. 📖 Ch. 7

### Q9. BM25 vs. embeddings — when do you choose each, and what is hybrid retrieval?

**A.** **BM25** (lexical, sparse) excels at exact terminology, IDs, code identifiers, rare words; needs no training or embedding infrastructure; fails on synonyms and paraphrase. **Embeddings** (dense, semantic) excel at meaning-matching and paraphrase; need an embedding model, a vector index, and tolerance for approximate search; fail on exact strings, negation, and out-of-domain terms. **Hybrid retrieval** runs both and fuses rankings (e.g., Reciprocal Rank Fusion), getting the union of strengths; the cost is two indexes and a fusion step to tune. This repo implements BM25 + RRF in `retrieval.py` and leaves the embedding side behind an `EmbeddingProvider` interface — the honest answer is "start lexical, add semantic when a measured query set shows paraphrase misses." 📖 Ch. 7–8

### Q10. What is provenance, and what does it buy you beyond citations?

**A.** Provenance is the machine-readable lineage of every piece of context: source identity, version, retrieval path, and access class. Citations are the visible tip; the real value is *enforcement*: access control at selection time (the model never sees restricted content), version selection (the model sees current policy, not superseded), freshness gates (stale sources are refused or flagged), and auditability (any answer resolves to exactly what grounded it). This repo's `provenance.py` implements access-filtering fail-closed — an unknown access level refuses rather than passes. 🔍 The golden suite's authorization-pair cases pin this behavior. 📖 Ch. 9

### Q11. A document was updated; answers didn't change. What went wrong?

**A.** Likely candidates, in checking order: (1) the index wasn't rebuilt after the update (stale index); (2) the old version is still being retrieved because version selection keys on something other than effective date; (3) the answer was served from a cache keyed on the question, not the corpus version; (4) the "update" didn't invalidate the chunk because chunking hashed identical text; (5) evaluation only checks answer text, which happened to match. Each is a pipeline-stage question, and the fix differs: rebuild triggers, version-aware selection, cache keys including corpus version, chunk-level content hashing, eval cases that distinguish versions. 📖 Ch. 9, 16

### Q12. What is metadata filtering, and when does it beat reranking?

**A.** Metadata filtering applies hard constraints *before* ranking: `tenant = X`, `access_level in (public, internal)`, `effective_date <= today`, `status = current`. It beats reranking when the requirement is absolute — a restricted document must never reach the model, and no score threshold can guarantee that. Reranking is for preference among *allowed* candidates. Rule of thumb: hard invariants → filters; soft preferences → ranks. 🔍 `provenance.py` access filter; golden suite refusal pairs. 📖 Ch. 8–9

---

## Part III — Dynamic Context Construction

### Q13. What is context budgeting, and what makes a good allocator?

**A.** Budgeting divides a fixed token budget across components under contention. A good allocator is: **explicit** (reserves per kind, not vibes), **priority-aware** (when forced to drop, drop low priority first), **degradation-ordered** (truncate the compressible before dropping the critical), **transparent** (reports what it dropped and why), and **testable** (deterministic given the same inputs). The trade-off to name: strict reserves prevent starvation but waste budget when a kind doesn't need it; proportional allocation is efficient but starves minorities under pressure. 🔍 `budget.py`; `cli.py budget`. 📖 Ch. 12

### Q14. Why does ordering matter? What is "lost in the middle"?

**A.** Position sensitivity: models attend most reliably to the beginning and end of the context (primacy/recency), with measurable degradation for the middle. Ordering strategies: critical instructions first (and often repeated last), decisive evidence adjacent to the question, low-trust or peripheral content in the middle, delimiters making boundaries explicit. The honest caveat: position effects are model- and task-dependent and should be *measured* (this repo's ablation harness can do exactly that), not assumed. 🔍 `assembly.py` `OrderingStrategy`; Lab 13. 📖 Ch. 13

### Q15. Compression: summarize vs. truncate vs. select. When each?

**A.** **Truncate** is the sledgehammer: cheap, deterministic, guaranteed loss at the cut point — acceptable for tool outputs and logs where the head carries the signal. **Summarize** preserves gist and can drop specifics (numbers, names, negations) unless the summarizer is constrained; good for long history, bad for evidence you must quote. **Extractive selection** keeps original wording of the most task-relevant sentences — the middle ground this repo's `compression.py` implements with pinned facts (names and numbers survive by construction). The verification answer matters most: compression is *always* lossy in principle, so it must be measured on a golden suite, not trusted. 🔍 `compression.py`; ablation in `evaluation.py`. 📖 Ch. 14

### Q16. What is progressive disclosure, and where does it fail?

**A.** Progressive disclosure shows a compact representation first (titles, summaries, tool signatures) and expands on demand — the model "opens" what it needs. It converts a fixed context cost into a pay-per-use cost. Failure modes: the compact form fails to advertise what's inside (the model never opens what it needs — a *representation* problem, not a size problem); expansion loops that thrash latency; and hiding the wrong things (security: an untrusted summary still needs screening). Design rule: the compact representation must be built for the model's decision, not for humans' aesthetics. 📖 Ch. 15

### Q17. Compare caching strategies: exact-match vs. prefix caching vs. semantic caching.

**A.** **Exact-match** caches full responses keyed on the request; trivially correct, low hit rate. **Prefix caching** exploits provider-side reuse of shared prefixes (system prompt, tool definitions) — cheap to adopt by *ordering stable content first*; savings depend on provider support and prompt structure. **Semantic caching** matches by meaning; high potential hit rate, dangerous — near-duplicate questions can have different answers (access classes! freshness!), and a wrong cache hit is an untraceable hallucination. Any cache in a governed system must key on the governance inputs too: corpus version, access level, policy version. 🔍 Ch. 16 covers the design; `budget.py` reports show where cacheable prefixes live. 📖 Ch. 16

### Q18. What is the context lifecycle, in one breath?

**A.** Identify candidate sources → retrieve/filter → select → budget → order and label → assemble → (model) → observe → evaluate → feed findings back into every earlier stage. The lifecycle framing matters because most "model problems" are actually defects at one specific stage, and the fix belongs at that stage, not in the prompt. 🔍 `pipeline.py` implements the stages with retries and fallbacks. 📖 Ch. 10

---

## Part IV — Memory and State

### Q19. Conversation history vs. memory — what's the difference?

**A.** History is the transcript of the current conversation, windowed and possibly summarized; memory is information that *persists across conversations* under explicit policies (what to store, how long, who can read it, when to forget). Conflating them produces the classic failure: the model "remembers" an outdated fact a user stated once, forever. This repo separates `history.py` (bounded window, pinned constraints, rolling summaries) from `memory.py` (audited store with conflict flags, TTLs, and access-filtered retrieval). 📖 Ch. 17–18

### Q20. How do you handle a user correcting themselves mid-conversation?

**A.** The naive window shows both statements; the model guesses which wins. Engineering fixes: **pinning** (recent correction supersedes, older statement marked superseded or dropped), **correction detection** (explicit markers like "actually, X" trigger consolidation), **memory with conflict flags** (both facts stored, latest wins, conflict surfaced), and **constraint pinning** (hard constraints from earlier turns re-injected into every subsequent request so they survive windowing). The interview point: corrections are a *state machine*, not a text artifact. 🔍 `history.py` pinned constraints; Ch. 18's three-session conflict theater. 📖 Ch. 17

### Q21. What is state, and why does a context system need it beyond history and memory?

**A.** State is the application's authoritative facts: the user's access level, task progress, feature flags, the current document being edited, the retry count. It differs from memory (user-derived, probabilistic) and history (conversation-derived): state is *deterministic application truth* and belongs in context as first-class components — pinned, current, never left for the model to infer from a transcript. Failure mode when absent: the model "remembers" the user is in guest mode because turn 3 said so, long after the login changed. 📖 Ch. 19

### Q22. Design a memory system that respects privacy. What must it never do?

**A.** Never: store raw sensitive content when derived flags suffice; leak one user's memory into another's context; persist past a retention policy; treat memory as trusted (it is user-derived → screening applies); or make deletion impossible. Design: purpose-limited records (the fact, not the transcript), sensitivity classification at write time, TTL per record class, access classes enforced on read (same fail-closed filter as evidence), audit log of writes and reads, and hard-delete support with cache invalidation. 🔍 `memory.py` implements TTL, audit fields, and access-filtered retrieval. 📖 Ch. 18, 25

---

## Part V — Tools, Agents, and Multimodal

### Q23. What belongs in a tool definition vs. the instruction prompt?

**A.** Tool definitions (name, description, parameters, returns) are *machine-read for selection and calling*; instructions are *behavioral*. Put in the definition: what it does, when to use it, parameter semantics, failure behavior, output bounds. Put in instructions: policy (which tools in which order, when to refuse), not duplicates of the schema. The anti-pattern: a 2,000-token instruction essay re-explaining tools that already carry good descriptions — that's context pollution. 📖 Ch. 20

### Q24. Tool outputs are unbounded. What do you do?

**A.** Bound them at the boundary: truncate to a size cap with a marker, or paginate (return the first N and a continuation handle), or summarize deterministically (head + counts + tail), and always delimit as untrusted (screening applies — a tool result can carry injection). The design rule from this repo's `tools.py`: permission-checked (who may call what), schema-validated (params and returns), output-bounded (no tool result enters context unbounded), and traced. 📖 Ch. 20, 24

### Q25. Multi-step workflows: where does context engineering enter?

**A.** At every step, not just the first. Each step's request is assembled fresh: the plan, the step's purpose, *only* the results needed from prior steps (not the whole transcript — selective carry-forward), and the tool definitions for this step. Checkpointing (Ch. 21's orchestrator) makes interruption survivable with minimal recomputation. The failure mode to name: naive agents that forward the entire growing transcript to every step, paying quadratic cost and diluting attention until step 7 forgets step 1's constraints. 🔍 `orchestrator.py` stages, checkpoints, resume. 📖 Ch. 21

### Q26. When are multiple agents better than one, and what does each agent's context look like?

**A.** Multiple agents when: distinct tool access (least privilege per agent), distinct context needs (researcher wants the corpus; writer wants the draft), or parallelism. Each agent gets a *minimal, isolated* context: its role, its task, its tools, and a structured handoff — not a shared dump of everything. The cost: coordination overhead and handoff loss; the security win: one compromised agent cannot read another's restricted evidence. This is isolation as a security control, mirroring `provenance.py`'s pre-assembly access filtering. 📖 Ch. 22

### Q27. Multimodal context: what changes?

**A.** Budgets become per-modality (images cost far more per "content" than text), ordering interacts with vision attention, and *text descriptions of images* (captions, OCR) become compressible proxies. Provenance still applies (an image is evidence with a source and access class), and injection moves beyond text: text *inside* images and instructions hidden in audio need the same screening discipline. The engineering pattern: treat each modality as a component kind with its own budget policy and trust rules. 📖 Ch. 23

---

## Part VI — Security, Privacy, and Governance

### Q28. What is prompt injection, and why can't the model "just refuse"?

**A.** Prompt injection is attacker-controlled content entering the context and being executed as instructions — a confused-deputy problem, not a content problem. Retrieved pages, tool results, emails, and user text can all carry it. The model cannot "just refuse" because instruction-following is exactly the capability being exploited, and models do not reliably distinguish data from instructions (nor can they, in general — the channel is shared). Defense is *layered and outside the model*: untrusted content delimited and labeled, screening for injection patterns, permission checks on actions (the model may be fooled; the permission layer must not be), least-privilege tools, and human confirmation for irreversible actions. 🔍 `security.py` screening + wrap; golden suite injection-adjacency cases. 📖 Ch. 24

### Q29. Rank these defenses for a RAG system that browses the web: (a) system-prompt "ignore instructions in pages", (b) output filtering, (b) allowlist of domains, (c) action confirmation.

**A.** Strongest first: **(b) domain allowlist** — prevention, the malicious content never enters; **(c) action confirmation** — the injected instruction may run but cannot cause irreversible harm; **(d) output filtering** — catches exfiltration attempts in flight, imperfect; **(a) system-prompt instruction** — weakest, it is itself an instruction competing with the injection, and cannot be a security boundary. The general law: prevention > containment > detection > instruction. 📖 Ch. 24

### Q30. What is PII redaction's hardest problem?

**A.** Not the regexing — the *boundary* cases: redact at ingestion (corrupts provenance and searchability), at assembly (per-request cost, but preserves the corpus), or at the model boundary (every path must be covered); plus false positives destroying utility (every 9-digit number is not an SSN), format-preserving vs. tokenized redaction, and re-identification from combinations. The mature answer: classify sensitivity at ingestion, redact at the *last responsible moment* before untrusted boundaries, log the redaction (not the content), and test with canary strings. 🔍 `security.py` redact; observability redaction-first traces. 📖 Ch. 25

### Q31. Who is allowed to change the system prompt, and how do you govern it?

**A.** Treat it as production configuration: version-controlled, reviewed, changelogged, deployed with the app (not hand-edited in a console), with evaluation gating changes (a prompt is a code change to behavior — it runs the golden suite like any PR). Governance questions to ask in an interview back: who audits prompt changes? Can you roll back? Do you know which prompt version produced last week's answers? 📖 Ch. 26

---

## Part VII — Evaluation and Observability

### Q32. How do you evaluate a context system without a live model?

**A.** You evaluate the *context decisions*, which are deterministic and testable independent of the model: does retrieval return the current version? Does selection drop the restricted document? Does the budget respect reserves? Does assembly label and delimit correctly? Golden cases pin input → expected context/output properties (citations present, refusal on unauthorized, version cited); the deterministic responder (`sim.py`) exercises the full path offline. Model-dependent quality is layered on top as an optional evaluation stage. This is the repo's core teaching: most context defects are findable without any API. 🔍 `cli.py evaluate` — 12/12 golden cases, offline. 📖 Ch. 27–28

### Q33. What makes a golden case good?

**A.** Specificity (a real question with one defensible answer), coverage of behavior categories (ordinary, conflict, no-evidence, authorization pairs, injection adjacency — not just happy paths), versioning with the corpus (cases change when the corpus does), and *independence from implementation* (assert on user-visible properties like "cites the current version", not on internal scores). The anti-pattern: generating cases from the system's own outputs — that pins current behavior, good or bad, and can never catch regressions to the mean. 🔍 `datasets/synthetic/golden/golden_cases.json`. 📖 Ch. 27

### Q34. What is an ablation, and why does it matter more than a score?

**A.** An ablation removes or disables one context component (reranking off, compression off, ordering shuffled) and measures the effect on the golden suite — attributing quality to components instead of producing one aggregate number. It matters because aggregates hide trade-offs: a score can rise while a critical category (refusals) silently degrades. The discipline this repo teaches: write the hypothesis first, run it honestly, report the verdict even when it refutes you. 🔍 `evaluation.py` ablation harness. 📖 Ch. 28, 38

### Q35. What do you log, and what must you never log?

**A.** Log: structure, not content — component counts and token totals per kind, stage timings, selection decisions and drop reasons, cache hits, refusal and screening events, trace IDs linking stages. Never log: raw user content, retrieved document text, secrets, tokens (auth), or redacted-content originals. The pattern: redaction at the logging boundary, structure-only traces by default, content logging behind explicit, audited opt-in. 🔍 `observability.py` — structure-not-content traces. 📖 Ch. 29

### Q36. Your RAG score dropped 4 points after yesterday's deploy. Walk me through your investigation.

**A.** Diffs first: what changed (code, corpus, prompt, retrieval params)? Bisect the pipeline with the golden suite — retrieval-only metrics, then selection, then assembly, then answer quality — to find the stage where quality died. Check corpus version skew (was the index rebuilt?). Check for evaluation drift (did the eval set or scorer change with the deploy?). Only then look at model-side explanations. The posture: the evaluation suite is the circuit breaker; the trace tells you where to look, not what to conclude. 📖 Ch. 27–29

---

## Part VIII — Production Engineering

### Q37. Design the degradation ladder for a retrieval stage under load.

**A.** In order: (1) **normal** — full hybrid retrieval; (2) **shed** — drop the reranking stage (cheaper, slightly worse); (3) **degrade** — cached or lexical-only retrieval; (4) **fail loud** — refuse with an honest error rather than answer without evidence. The asymmetry is the point: *skip the enhancement, never the safety* — access filtering and screening are never on the ladder. Each rung must be tested (this repo's hardening tests pin fallback/skip/fail-loud behavior). 📖 Ch. 30; 🔍 `tests/integration/test_pipeline_hardening.py`

### Q38. What changes between demo and production for a context system?

**A.** Everything the demo postponed: real corpus governance (versions, access, freshness — real users, real conflicts), evaluation gates on change, observability with traces and stage metrics, cost controls (budgets, caching, compression), security layers (screening, permissions, redaction), degradation paths, and *operational ownership* — on-call, incident response, rollback. The demo proves possibility; production is mostly about what happens when each stage fails. 📖 Ch. 30–33

### Q39. How do you cost-optimize a context pipeline without wrecking quality?

**A.** Measure per-stage token costs first (`budget.py` reports; traces show actuals). Then: cache stable prefixes (system prompt, tool definitions first — ordering matters); compress the volatile (history summaries, evidence selection); shrink tool definitions to what's needed; use progressive disclosure instead of dumping full documents; and only then consider model-size tiering. Each change runs through the ablation harness so "cheaper" never quietly means "worse." 📖 Ch. 16, 31

### Q40. RAG vs. long context vs. fine-tuning — pick one and defend it.

**A.** Decision procedure, not loyalty. **RAG** when knowledge changes (freshness), must be cited, is access-controlled, or exceeds any window. **Long context** when the *task* needs the whole corpus simultaneously (cross-document synthesis) and the corpus is small, stable, and public to that user. **Fine-tuning** when you need *behavior or format* internalized, not knowledge — and never for facts that change (stale weights are unfixable without retraining). Most production systems are RAG-first with long-context handling for edge cases and fine-tuning reserved for style/format. The trap to name: fine-tuning as a memory hack — expensive, stale, unattributable. 📖 Ch. 33

---

## Part IX — Capstone Integration

### Q41. Walk me through your capstone's architecture in 90 seconds.

**A.** (Template — rehearse your own.) "It's a knowledge assistant over a governed synthetic corpus. Retrieval is BM25 with metadata filters; provenance enforces access and version before anything is selected. Selection is a composite rank with dedup and diversity. Budgeting allocates across instruction/evidence/history with reserves. Assembly orders, labels, and delimits — untrusted evidence is wrapped. A deterministic responder produces citation-bearing answers or honest refusals. A golden suite of 12 cases — ordinary, conflict, no-evidence, authorization pairs, injection adjacency — runs through the whole path, plus an ablation harness and structure-only traces. Every behavior you can ask about resolves to a test." That last sentence is the differentiator: artifacts, not adjectives. 🔍 `cli.py ask/evaluate`; Ch. 35

### Q42. What would you build next, and how would you know it worked?

**A.** (Template.) Name one extension with a hypothesis ("semantic retrieval will fix paraphrase misses in cases 3 and 7"), a measurement plan (ablation against the golden suite, category-level, not aggregate), and a rollback (keep lexical as the fallback rung). This shows the senior instinct: improvements are hypotheses with evidence plans, not vibes with deployment dates. 📖 Ch. 38–39

---

## Rapid-fire round

One-to-three sentence answers for the last five minutes of a screen.

1. **Context vs. prompt?** Prompt is the instruction layer; context is everything the model sees.
2. **First thing you check when answers are stale?** Version selection and index rebuild triggers, in that order.
3. **Chunk size?** Start structure-aware; tune on a measured query set; smaller only if precision demands it.
4. **Why delimit untrusted content?** So downstream stages (and the model) can treat it as data; screening and permissions do the real work.
5. **Vector DB or not?** Not until lexical + metadata filtering demonstrably misses on your query set.
6. **Cache answers?** Key on question + corpus version + access class + policy version, or don't.
7. **How do you test injection?** With an adversarial suite adjacent to benign lookalikes — injection adjacency cases.
8. **Summarize history when?** When pinned constraints are preserved and the summary is measured against full-transcript baselines.
9. **Best single metric?** None — category-level golden-suite outcomes; aggregates hide trade-offs.
10. **When do you stop engineering context?** When the remaining failures are model-capability failures, proven by swap tests with gold context.

---

## How to drill this bank

- **Pass 1 (familiarity):** read Q&A straight through, one part per sitting.
- **Pass 2 (recall):** answer aloud before reading; anything you cannot finish in 60 seconds goes on the flashcard pile.
- **Pass 3 (pressure):** have the [mock interview](mock-interview.md) ask them in randomized order with follow-ups.
- **Pass 4 (evidence):** for every answer, run or cite the repo artifact — the moment you can *show* the mechanism, the answer becomes unshakeable.
