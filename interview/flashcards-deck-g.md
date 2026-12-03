# Flashcard Deck G — Coding and Take-Home

> Deck G extends the flashcard system for coding screens and take-homes: the reflexes that make implementation interviews pass. Same rules: one breath per answer; two misses = leech → [coding challenges](coding-challenges.md).

| # | Prompt | Answer |
|---|---|---|
| 1 | First thing you write in a take-home? | The test list / assertions — before any implementation |
| 2 | The take-home's highest-signal 20 lines? | The honest refusal branch |
| 3 | Chunks are anonymous strings — what's missing? | Provenance: source, section, position |
| 4 | Filters vs. rerank in code review terms? | Filters = pre-ranking invariant; rerank = preference among allowed |
| 5 | Delimiter breakout — the fix? | Escape the delimiter inside content (and test with a malicious doc) |
| 6 | Fail-closed, concretely? | Unknown access level → return [], raise, or refuse — never best-effort pass |
| 7 | Supersession, concretely? | Filter `status != current` before ranking — never "hope v2 outranks v1" |
| 8 | Why is a saturation test part of BM25? | Proves you implemented k1, not raw term counts |
| 9 | What does every drop need in the report? | A reason string — allocation is explainable or broken |
| 10 | String-equality assertions on model output? | Banned — behavioral assertions (facts present, sources cited) instead |
| 11 | Golden runner reports per …? | Category — a category failing must be visible without re-running |
| 12 | What's in a trace and never in a log? | Decisions, counts, timings — never content |
| 13 | Canary test, one line? | Plant fake PII; assert absent from outputs/logs, present in redaction counts |
| 14 | Cache key in a governed system? | question + corpus version + access class + policy version |
| 15 | What to skip in a 3-hour take-home? | Embeddings, UI, streaming, Docker — each named in the README with the upgrade path |
| 16 | README's most-read section? | The trade-offs table: decision, alternative, why this way |
| 17 | "What breaks at 100k docs?" — answer shape? | Index scale, rerank latency, freshness triggers — stage by stage |
| 18 | Injection in the follow-up: walk …? | The layers: screening caught/wrapped, permissions contain — name the enforcing layer |
| 19 | Test for pinned constraints? | Window to zero; assert the pin still renders in the assembled text |
| 20 | One more day — answer shape? | Exactly one thing + its measurement plan, not a wish list |

Deck G drills the *reflexes*, not the knowledge: the moment a screen says "implement retrieval," your hand should already be writing the predicate before the ranker.
