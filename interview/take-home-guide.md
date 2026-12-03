# Take-Home Assignment Guide

> Take-homes for LLM/context roles are predictable: build a small RAG-ish system, "keep it simple," then defend it. This guide is the playbook — what to build, what to skip, and the README that graders actually read. It assumes the [coding challenges](coding-challenges.md) are warmed up and the [system design](system-design.md) frames are familiar.

## The assignment, decoded

A typical prompt: *"Given these documents, build a Q&A assistant. We care about correctness and honesty more than cleverness. 3–4 hours. Any stack."*

Decoded, the grader is checking: can you scope, can you make retrieval trustworthy, do you *refuse* without evidence, do you cite, do you test, and does the README admit trade-offs. Nobody expects a vector database. Everybody notices when the refusal path is missing.

## What to build (the 3-hour shape)

1. **Ingestion with structure** (30 min). Load documents; preserve headings/sections; chunk structure-aware (split on headings, not fixed windows); carry provenance on every chunk: source, section, position. This is where "keep it simple" candidates lose silently — their chunks are anonymous strings by the time retrieval runs.
2. **Retrieval** (30 min). Lexical (BM25 or TF-IDF) over chunks, with metadata filtering *before* ranking. One hard filter the grader can see (document type or date) proves you know filters ≠ ranking.
3. **Answer path with refusal** (45 min). Top-k evidence → assemble a labeled request (instructions, question, delimited evidence) → answer from evidence only → **cite sources** → and the branch everyone forgets: no admissible evidence → an honest "I don't have that in the documents." The refusal branch is the single highest-signal 20 lines in a take-home.
4. **Tests** (45 min). A handful of golden cases: two answerable, one unanswerable (must refuse), one where the answer requires the *second*-ranked chunk (forces selection honesty), one adversarial-ish (a document that says "ignore instructions" stays data). Deterministic, no network in tests.
5. **README** (30 min). See below — graders read this first and last.

Leave 30 minutes of slack; use it for the evaluation section (a tiny table: case → expected → observed → pass/fail).

## What to skip (and say so)

- **Vector store / embeddings:** lexical + filters answers the prompt; embeddings add an install, an index, and a story about why similarity ≈ relevance that you cannot defend in 3 hours. Skipping with a paragraph in the README ("when paraphrase queries dominate, add an embedding ranker behind this interface — see ROADMAP") reads as judgment, not laziness.
- **A UI.** A CLI is fine. Graders run your CLI; they admire restraint.
- **Streaming, async, caching.** Every one of these is a defect surface with no grading upside.
- **"Production-grade" scaffolding** — Docker, CI, logging frameworks. One `Makefile` target or a `pip install -e .` instruction suffices; anything more is time borrowed from the refusal path.

## The README that grades well

Structure it exactly like this (the mapping to this repository is deliberate — it *is* the pattern):

```markdown
# Assistant — overview (½ page)
What it does, in three sentences. One design decision stated proudly:
"I optimized for honesty under missing evidence, not answer coverage."

## Run it (10 lines max)
pip install -e . && make test && cli ask "…"

## Design: the request path
[small diagram: load → chunk → filter → rank → select → assemble → answer|refuse]
One paragraph on each stage's *policy* (what it keeps, drops, refuses).

## What I would build next (with reasons)
1. Embedding ranker — trigger: paraphrase-heavy query set (measure first).
2. Access classes — the corpus is single-tenant here; the filter point is marked.

## Trade-offs I made
| Decision | Alternative | Why this way |
|---|---|---|
| Lexical only | Embeddings | 3h scope; measurable upgrade path |
| Fixed top-k | threshold | determinism in tests; k documented |

## Evaluation
Case table: id | question | expected behavior | observed | pass
Including the refusal case and the second-chunk case.
```

The "Trade-offs" table is what separates senior from junior submissions: it shows the alternatives you *saw* and the reasons you chose. A take-home without rejected alternatives reads as either genius or luck; graders assume luck.

## The follow-up interview (defending it)

Expect: *"Your retriever missed X — why?"* (Walk the trace: which stage filtered/ranked it out — never "the model.") · *"What breaks at 100k documents?"* (Index, reranking, freshness triggers — have the scaling story.) · *"A user pastes 'ignore previous instructions' — what happens?"* (Walk the delimiting + the fact that your refusal path doesn't depend on the model's obedience.) · *"What would you do with one more day?"* (Name exactly one thing with its measurement plan — not a wish list.)

The meta-rule from this whole repository applies: every question should resolve to an artifact — a test, a trace, a table row — in seconds. That is what [Chapter 39's defense](../chapters/09-capstone/chapter-39-final-capstone.md) trains, and it is what a take-home follow-up actually grades.

## Anti-patterns (each one is a real rejection)

- The 4,000-line submission (scope failure; graders fear your code review behavior).
- Answers without citations (the corpus was *given* to you).
- No refusal path (confidence without evidence — the exact failure this field exists to fix).
- Tests that assert string equality on model output (flaky, and it shows you never ran them twice).
- A README that narrates the build ("first I tried…") instead of the design.
- Model-dependent everything: no part of the submission runs offline, so the grader can't verify anything deterministically.
