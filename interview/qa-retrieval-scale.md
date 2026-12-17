# Q&A — Search and Retrieval at Scale

> Interview questions on scaled search, per Knize's *Scaling Search and Retrieval* (TOC-level source; see `references/books.md`) and the [sharded retrieval lab](../labs/lab-sharded-retrieval/README.md). Same five-part shape as the [Q&A bank](qa-bank.md).

### Q-S1. How does an inverted index work, and what makes search fast?

**A.** An inverted index maps each term to its **postings list** — the documents (with positions) containing it. A query intersects/merges postings instead of scanning documents: cost grows with the *rarest term's* postings, not the corpus. Our `LexicalIndex` implements the concept from scratch; BM25 adds term-frequency saturation and length normalization on top. Trade-off to name: index size and build cost vs. query latency; every update must touch the postings.

### Q-S2. What changes when you shard an index?

**A.** Three things. **Statistics:** BM25's document frequency is computed per index, so per-shard scores differ from global scores — sharded top-k is only *approximately* the unsharded ranking (the lab demonstrates this exactly: top-1 agrees, order drifts). **Operations:** scatter/gather needs local top-k per shard and a global merge; latency becomes the slowest shard. **Failure:** a dead shard must degrade visibly (named, reported — never silently fewer results). Production answer: global term statistics or accepted-and-measured drift.

### Q-S3. ANN search / HNSW — what problem do they solve, and what do they cost?

**A.** Exact nearest-neighbor over dense vectors is O(N) per query; ANN indexes (HNSW: a navigable small-world graph) answer in ~O(log N) by accepting *approximate* results. Costs: index build time and memory (graph layers), a recall/latency dial (efSearch), and reindexing pain on updates — deletes are especially awkward in HNSW. When to reach for it: dense retrieval at corpus sizes where exact scan latency dominates; below that, exact cosine (our `DenseRetriever`) is simpler and perfect.

### Q-S4. How do you keep a search index fresh while it serves traffic?

**A.** Versioned indexes: build the new index offline, atomically swap the pointer, retire the old version after in-flight queries drain. The trap this curriculum keeps returning to: **answer caches keyed without corpus version serve stale hits after the swap** — cache keys must include the index version. Verify: the freshness skill and the golden version-pair cases.

### Q-S5. Does sharding interact with access control?

**A.** Yes, dangerously. Shared shards compute shared statistics: the document frequency of a rare term discloses that *some other tenant* has documents about it — an information-disclosure channel. Tenant-aligned shards (or per-tenant statistics) close it. And authorization predicates must run on **every shard regardless of topology** — access control can never depend on where data happens to sit (our per-shard predicate tests pin this).

### Rapid fire

1. Postings list? term → documents+positions; the structure that makes lexical search sublinear.
2. Recall vs. latency in ANN? A dial (efSearch); choose per use case and *measure*.
3. Replication buys what? Availability and read throughput; costs consistency complexity.
4. Global top-k from shards? Each shard's local top-k contains the global candidates *for that shard*; merge is then correct up to score drift.
5. The scaling question to ask back? "What's the query latency p99 budget, and what's the staleness budget?" — the two constraints every design turns on.
