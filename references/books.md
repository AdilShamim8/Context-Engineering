# Selected Books — Access Status and Use

> The four books named for this upgrade, what each covers, and exactly how they were used. The honesty rule: **access status is stated per book**; nothing behind a paywall was bypassed, downloaded, or redistributed.

## 1. *Context Engineering with DSPy* — Mike Taylor (O'Reilly)

**Access status:** table of contents and public description only. **Used for:** topic orientation — context failure diagnosis, DSPy signatures/modules, evaluation-driven development, few-shot and instruction optimization, agentic retrieval, context editing/memory. **Repository artifact:** the [DSPy advanced track](../docs/advanced-tracks/dspy.md) and `adapters/dspy_track.py` (independent implementation of the *public* DSPy API and the evaluation discipline the curriculum already taught). **Not done:** no book examples, exercises, or diagrams were copied.

## 2. *Scaling Search and Retrieval for Contextual AI* — Nicholas Knize (O'Reilly)

**Access status:** table of contents only. **Used for:** the scaling topic list — inverted indexes, query planning, sparse/dense/hybrid retrieval, ANN and HNSW, distributed search, sharding/replication/caching, index versioning, access-aware retrieval. **Repository artifact:** `sharded.py` (deterministic teaching simulator: scatter/gather, global merge, per-shard statistics drift, visible partial failure) and the [sharded retrieval lab](../labs/lab-sharded-retrieval/README.md), plus the [retrieval-at-scale Q&A](../interview/qa-retrieval-scale.md). **Not done:** no production distributed engine was built from scratch — the simulator's docstring says so, and that is the point.

## 3. *AI Engineering* — Chip Huyen (O'Reilly)

**Access status:** table of contents plus the author's **public** companion repository ([aie-book](https://github.com/chiphuyen/aie-book)). **Used for:** the evaluation methodology orientation — component-level evaluation, dataset engineering, model selection, cost/latency, production feedback loops (chapters 3–6, 8, 10 by topic). **Repository artifact:** `metrics.py` (Precision@K, Recall@K, hit rate, MRR, nDCG@K, unauthorized count; context-level coverage/redundancy/utilization) with hand-computed tests. **Not done:** no book figures or datasets reproduced; metric definitions follow standard IR formulations.

## 4. *Agent Skills* — Lucas Soares (O'Reilly)

**Access status:** table of contents only. **Used for:** the skill-architecture topic list — progressive disclosure, skill discovery/selection, resource loading, skill evaluation, lifecycle, security. **Repository artifact:** `skills.py` (discovery, frontmatter validation, traced selection, budget-aware loading, path confinement) and the six example skills under `skills/`, aligned with the public [Agent Skills specification](https://agentskills.io/specification). **Not done:** no book content copied.

## Rules followed (stated for reviewers)

1. No paywall bypass; no scraping; no redistribution of book text, PDFs, diagrams, or exercises.
2. A reading subscription is not republishing permission — nothing from any book appears here.
3. All implementations are original; public primary sources (papers, specs, docs) are cited per artifact in the [source map](source-map.md).
4. Anything that could not be accessed is documented (above) — the TOCs oriented the gap analysis; the code is ours.
