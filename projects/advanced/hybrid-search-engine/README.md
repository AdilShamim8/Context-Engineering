# Project — Hybrid Search Engine (Advanced)

> Tier: Advanced · Prerequisites: Parts II, VII (Ch. 7–9, 27) · Builds on: `retrieval.py`, `embeddings.py`, `metrics.py`, `sharded.py` · Upgrade Phase 10, Project 2

## Problem statement

Build a search service over the Nimbus corpus that exposes **three retrieval modes behind one interface** — lexical (BM25), dense (cosine via an `EmbeddingProvider`), and hybrid (RRF fusion) — with metadata filters, access control, and a benchmark report proving which mode wins on which queries. The deliverable is the *comparison*, not the engine.

## Architecture

```text
query → normalize → [metadata filters: tenant, access, status, freshness]
      → lexical branch (BM25)  ─┐
      → dense branch (provider)─┤→ RRF fuse → top-k → citations + trace
      → (optional rerank stage) ┘
```

Reuse, don't rebuild: `LexicalIndex`, `DenseRetriever`, `hybrid_search`, `rrf_fuse`, `evaluate_retrieval` (metrics.py). The sharded simulator (`sharded.py`) is the scale extension: run the same interface over shards and report the drift.

## The system to build

1. **One interface, three modes** — a `SearchEngine.search(query, mode, k, filters)` with mode `"lexical" | "dense" | "hybrid"`.
2. **Filters before ranking, fail-closed** — the access predicate from `provenance.py`, never post-hoc.
3. **Provider boundary honored** — dense mode takes any `EmbeddingProvider`; the synthetic hashing provider is the default test fixture (label it synthetic everywhere it's reported).
4. **The benchmark** — the fixed-relevance query set from the [retrieval metrics lab](../../../labs/lab-retrieval-metrics/README.md); report P@K, R@K, hit rate, MRR, nDCG@K per mode, per query; state regressions honestly.
5. **Scale extension (stretch)** — wrap the engine in `ShardedSearch`, report healthy vs degraded results, and name the df-drift you observe.

## Deliverables

The engine (or thin composition over the library), the benchmark report with actual numbers, and a two-paragraph verdict: when dense earns its infrastructure (evidence: which queries lexical missed) and when it does not.

## Security and reliability trade-offs

Access filters run in every mode (topology never weakens authorization); tenant-aligned access in cache keys if you add response caching; the dense provider's version is recorded with every result set (embedding drift is a silent regression).

## Evaluation

`evaluate_retrieval` per mode on the fixed query set; the unauthorized-retrieval count must be zero in every mode (test it with a restricted caller). Definition of success: you can defend every number in the benchmark table from a trace, and your verdict names the query shapes each mode wins.

## Extension exercises

1. Add a reranking stage (authority + version, per the failure lab's mode-2 reranker) and measure its cost/precision trade.
2. Swap the synthetic provider for a real local embedding model behind the interface; re-run the benchmark and report what moves — with the synthetic results kept as the control group.
