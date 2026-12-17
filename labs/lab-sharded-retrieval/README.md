# Lab — Sharded Retrieval and Partial Failure

> Time: ~35 minutes · Deterministic · Chapter tie-ins: 8, 9, 30 · Upgrade Phase 3E
> Success criterion: you can explain WHY sharded top-k is only approximately the unsharded ranking — in terms of index statistics

## Objective

Make scaled-search architecture executable: partition the corpus into shards, scatter a query, gather local top-k, merge globally — then break a shard and watch the degradation happen *visibly* (named, reported, never silent).

## Run it

```bash
PYTHONPATH=src python labs/lab-sharded-retrieval/experiment.py
# or: PYTHONPATH=src python -m context_engineering.cli labs lab-sharded-retrieval
```

## What to watch for

1. **Healthy path:** sharded top-5 vs unsharded BM25 top-5 — usually agreeing on the top result, sometimes disagreeing on order. The reason is the lesson: **BM25's document-frequency statistics are computed per shard**, so local scores are weighted differently than global ones. Production systems shard with global term statistics or accept and measure this drift.
2. **Partial failure:** one shard fails → fewer or different results, `DEGRADED` in the report, the failed shard named. Nothing crashes; nothing lies.
3. **All shards fail:** empty results, still reported honestly.

## Instructions

1. Predict first: which queries will show order drift between sharded and unsharded? Why those?
2. Run; find one query where the top-1 differs (or confirm agreement — then say which property of the corpus made them agree).
3. Fail shard 0 and re-run: did your expected top-1 survive? Was it owned by the failed shard?
4. Deliverable: two sentences — (a) the df-statistics explanation in your own words, (b) when tenant-aligned shards are safer than shared shards (hint: df as an information-disclosure channel).

## Definition of success

You can state the scatter/gather guarantees: local top-k *contains* the global top-k candidate set per shard; the merge is deterministic; failures degrade visibly; and authorization predicates must hold on every shard regardless of topology.
