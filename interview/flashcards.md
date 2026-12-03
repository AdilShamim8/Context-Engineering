# Flashcards — Rapid Recall

> Q/A pairs for the last 48 hours before an interview. Cover the answer column (or have someone quiz you); anything you miss twice goes on a "leech list" for the final evening. Keep answers to one breath — if you need a paragraph, the concept isn't loaded yet; go back to the chapter.

## Deck A — Foundations

| # | Prompt | Answer |
|---|---|---|
| 1 | Context engineering vs. prompt engineering | Prompt = instruction layer; context = everything the model sees at inference |
| 2 | Name the component kinds | Instruction, user input, history, evidence, memory, tool definition, tool result, state, derived |
| 3 | Why classify components? | Policies attach to kinds: trust, budgeting, compression, screening, citations |
| 4 | Three reasons big windows don't solve context | Cost/latency; attention dilution (lost in the middle); noise (relevance ≠ capacity) |
| 5 | Token estimation vs. counting | Budgets are in tokens; exact tokenizers are model-specific — calibrate estimators, know their error |
| 6 | First move when an answer is wrong | Capture the assembled request — it's the ground truth of what the model saw |
| 7 | Swap test for retrieval vs. model blame | Replace retrieved evidence with gold evidence; if fixed → retrieval, not model |
| 8 | What is "lost in the middle"? | Position sensitivity: models attend least to mid-context content |
| 9 | Ordering rule it drives | Critical content first (and last); untrusted/peripheral in the middle |
| 10 | Trusted vs. untrusted components | App-controlled = trusted; user/retrieved/tool content = untrusted (delimit + screen) |

## Deck B — Retrieval and knowledge

| # | Prompt | Answer |
|---|---|---|
| 11 | What makes a corpus governed? | Manifest: sources, authority, versions, access classes, freshness postures, owners |
| 12 | Chunking: the strongest lever | Structure-aware boundaries (split on headings/sections), not fixed windows |
| 13 | Small vs. large chunks | Small = precise retrieval, fragmented meaning; large = coherent, noisy |
| 14 | Overlap buys what, costs what | Buys boundary survival; costs duplicate storage/retrieval redundancy |
| 15 | BM25 strengths | Exact terms, IDs, rare words; no training, no embedding infra |
| 16 | BM25 weaknesses | Synonyms, paraphrase, cross-vocabulary |
| 17 | Embeddings strengths/weaknesses | Paraphrase and meaning; weak on exact strings, negation, out-of-domain |
| 18 | Hybrid retrieval | Lexical + semantic, fused (e.g., RRF) — union of strengths, two indexes + fusion to tune |
| 19 | Metadata filtering vs. reranking | Filters = hard invariants (absolute); reranking = preference among allowed |
| 20 | Provenance beyond citations | Access enforcement, version selection, freshness gates, auditability |
| 21 | Doc updated but answers stale — order of checks | Index rebuild → version selection key → cache key (corpus version included?) |
| 22 | When is a vector DB justified? | When a measured query set shows lexical + metadata demonstrably missing (paraphrase-heavy corpus) |

## Deck C — Construction

| # | Prompt | Answer |
|---|---|---|
| 23 | Good allocator properties | Explicit reserves, priority-aware, degradation-ordered, transparent (drop report), testable |
| 24 | Reserves vs. proportional budgets | Reserves prevent starvation but strand budget; proportional is efficient but starves minorities |
| 25 | Truncate vs. summarize vs. select | Truncate: cheap, guaranteed cut loss (tool output heads). Summarize: gist, loses specifics (history). Extract: original wording, pinned facts (evidence) |
| 26 | Compression's first law | Always potentially lossy → must be measured on a golden suite, never trusted |
| 27 | Pinned facts | Names/numbers/IDs survive compression by construction |
| 28 | Progressive disclosure | Compact form first, expand on demand — pay-per-use context; fails if the compact form doesn't advertise contents |
| 29 | Prefix caching requirement | Stable content ordered first (system prompt, tool defs); provider-dependent savings |
| 30 | Semantic caching's danger | Near-duplicate question ≠ same answer (access, freshness); wrong hit = untraceable hallucination |
| 31 | Cache keys in a governed system | Question + corpus version + access class + policy version |
| 32 | Context lifecycle, one breath | Identify → retrieve → select → budget → assemble → observe → evaluate → feed back |

## Deck D — Memory, state, agents

| # | Prompt | Answer |
|---|---|---|
| 33 | History vs. memory | History = current conversation transcript, windowed; memory = persistent across sessions, policy-governed |
| 34 | State | Deterministic application truth (access level, task progress) — pinned, never inferred from transcript |
| 35 | Mid-conversation correction | A state machine: pin the correction, supersede the old statement, surface the conflict |
| 36 | Pinned constraints | Hard constraints re-injected every request so they survive windowing |
| 37 | Memory classes with different policies | Project-shared (reviewed, long TTL), user preference (rolling, re-confirmed), ephemeral task (dies with task) |
| 38 | Memory trust level | Semi-trusted: user-derived → screening applies, never merged into instructions |
| 39 | Agent step assembly | Fresh per step: brief + step purpose + selected prior results (ledger), not transcript forwarding |
| 40 | Transcript-forwarding failure | Quadratic cost, attention dilution, early constraints lost by step 10 |
| 41 | Findings ledger | Structured claim/source/citation store — selective recall replaces full recall |
| 42 | When multi-agent | Distinct tool access (least privilege), distinct context needs, parallelism — cost is handoff loss |
| 43 | Multimodal budget change | Per-modality costs (images ≫ text per unit content); captions/OCR as compressible proxies |
| 44 | Injection in non-text | Text inside images/audio — same screening discipline, new channel |

## Deck E — Security

| # | Prompt | Answer |
|---|---|---|
| 45 | Prompt injection, one sentence | Attacker content executed as instructions — confused deputy, not a content problem |
| 46 | Why the model can't "just refuse" | Instruction-following is the exploited capability; data and instructions share a channel |
| 47 | Defense ordering law | Prevention > containment > detection > instruction |
| 48 | Rank: allowlist, action confirm, output filter, system prompt | Allowlist (prevention) > confirmation (containment) > output filter (detection) > system prompt (weakest — competing instruction) |
| 49 | What's never on the degradation ladder | Access filtering and screening — safety stages run or the request fails |
| 50 | Fail-closed access | Unknown/missing access level → refuse, never pass |
| 51 | Where do secrets belong? | Never in prompts or context — nothing in context is secret |
| 52 | PII redaction's hard part | Boundaries (ingest vs. assembly vs. model boundary), false positives, format preservation, re-identification |
| 53 | Canary strings | Planted fake PII used to verify redaction actually works |
| 54 | System prompt governance | Versioned config, reviewed, eval-gated, rollback — a behavior change is a code change |

## Deck F — Evaluation and production

| # | Prompt | Answer |
|---|---|---|
| 55 | Golden case categories (all five) | Ordinary, conflict, no-evidence, authorization pairs, injection adjacency |
| 56 | What makes a golden case good | Specific, category-covering, corpus-versioned, asserts user-visible properties, independent of implementation |
| 57 | Golden case anti-pattern | Generating cases from the system's own outputs — pins whatever the system does, good or bad |
| 58 | Ablation | Remove/disable one component, measure category-level effect — attributes quality to components |
| 59 | Why categories over aggregates | Aggregates hide trade-offs — a mean can rise while refusals silently degrade |
| 60 | Authorization pair | Same question, two access levels, two correct answers (one is a refusal) |
| 61 | What to log | Structure not content: counts, tokens per kind, timings, drop reasons, stage traces, cache hits |
| 62 | What never to log | Raw user content, retrieved text, secrets, redaction originals |
| 63 | Degradation ladder shape | Normal → shed enhancement (rerank) → degrade (cached/lexical) → fail loud; asymmetric by design |
| 64 | Fail loud means | Honest error over evidence-free answer |
| 65 | RAG vs. long context | RAG: changing, cited, access-controlled, large knowledge. Long context: small stable corpus needed whole for synthesis |
| 66 | Fine-tuning for knowledge? | No — stale weights, unfixable without retraining; fine-tune behavior/format, retrieve knowledge |
| 67 | Cost optimization order | Measure per-stage → cache stable prefixes → compress volatile → shrink tool defs → progressive disclosure → model tiering |
| 68 | When context engineering is done | Remaining failures are proven model-capability failures (gold-context swap tests) |

## Leech rule

A card missed twice in a session is a *leech*: stop drilling it wholesale, go back to its chapter, re-work its lab or code path, then return it to the deck. Leeches are conceptual gaps wearing flashcard costumes — the card can't fix what the chapter didn't cement.
