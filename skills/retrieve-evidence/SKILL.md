---
name: retrieve-evidence
description: Retrieve current, authorized policy evidence from the Nimbus Dynamics corpus using lexical search with provenance-aware filters.
when_to_use: when a task needs grounded policy documents, citations with source and version, or evidence for an answer.
version: 1
---

# Retrieve Evidence

## Purpose

Find the right *current, authorized* chunks in the governed corpus before any answer is attempted. This skill never answers questions — it gathers evidence.

## Procedure

1. Load the corpus with `load_chunks("datasets/synthetic/corpus")`; current versions only — superseded documents never answer (Ch. 9).
2. Build the access predicate FIRST: `AccessPolicy` for the caller's levels, fail-closed on unknown (retrieval.py's `predicate` argument).
3. Search with `LexicalIndex.search(query, k=5, predicate=...)` — filters before ranking, always.
4. If the query missed, rewrite before escalating: alias tables for vocabulary mismatch (Ch. 8), then decomposition for multi-part questions.
5. Return evidence WITH provenance: source_id, version, effective_date. Citations are derived from these — never from memory.

## Failure modes

- Stale answer: check the index rebuild trigger and the current-version filter before blaming retrieval ranking.
- Restricted leak: the predicate must run before scoring — verify with an authorization pair, not by inspection.

## Verification

```bash
PYTHONPATH=src python -m context_engineering.cli ask "How many remote days per week are allowed?" --show-trace
```

The trace must show the access filter applied pre-ranking and citations carrying version and date.
