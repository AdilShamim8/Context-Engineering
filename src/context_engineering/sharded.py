"""Sharded retrieval — a deterministic teaching simulator (Phase 3E).

NOT a production distributed search engine. This module exists to make
the architecture of scaled search *executable*: shard partitioning,
scatter/gather, global top-k merge, and partial-shard failure — the same
shapes a real distributed system uses (Knize's *Scaling Search and
Retrieval for Contextual AI* covers the production versions; see
references/books.md for access status), simulated deterministically so
every behavior is testable offline.

The honest lesson this simulator teaches for free:

- **Per-shard BM25 statistics differ from global statistics.** Document
  frequency (df) is computed per index, so a shard's local top-k uses
  different idf weights than the unsharded corpus. Global top-k merged
  from per-shard top-k is therefore *approximately* the unsharded
  ranking — usually agreeing on the top result, sometimes disagreeing
  on order. Run the lab and see it happen; this is why production
  systems either shard with global term statistics or accept and
  measure the drift.
- **Cross-tenant caution:** shared shard-level statistics can disclose
  corpus composition (df of a rare term leaks its presence in another
  tenant's documents). Tenant-aligned shards avoid the leak by design.
- **Partial failure degrades, never lies:** a failed shard contributes
  nothing, the report names it, and the caller sees `degraded=True`.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .retrieval import LexicalIndex


@dataclass
class ShardedReport:
    """What one sharded search actually did."""

    query: str = ""
    shards_queried: int = 0
    shards_failed: list = field(default_factory=list)
    results: list = field(default_factory=list)

    @property
    def degraded(self) -> bool:
        return bool(self.shards_failed)

    def summary(self) -> str:
        state = "DEGRADED" if self.degraded else "healthy"
        failed = f", failed: {self.shards_failed}" if self.shards_failed else ""
        return (
            f"sharded search [{state}]: {self.shards_queried} shards queried"
            f"{failed}, {len(self.results)} results"
        )


class ShardedSearch:
    """Scatter/gather over deterministic round-robin shards."""

    def __init__(self, chunks: list, n_shards: int = 4):
        if n_shards <= 0:
            raise ValueError(f"n_shards must be positive, got {n_shards}")
        if not chunks:
            raise ValueError("cannot shard an empty corpus")
        self._global_order = {id(c): i for i, c in enumerate(chunks)}
        self._shards: dict = {}
        for shard_id in range(n_shards):
            members = chunks[shard_id::n_shards]
            if members:
                self._shards[shard_id] = {
                    "index": LexicalIndex(members),
                    "chunks": members,
                }
        if not self._shards:
            raise ValueError("sharding produced no non-empty shards")

    @property
    def shard_ids(self) -> list:
        return sorted(self._shards)

    def partition_size(self, shard_id: int) -> int:
        return len(self._shards[shard_id]["chunks"])

    def shard_of(self, chunk_id: str):
        """Which shard owns a chunk id (or None)."""
        for shard_id, shard in self._shards.items():
            if any(c.chunk_id == chunk_id for c in shard["chunks"]):
                return shard_id
        return None

    def search(
        self,
        query: str,
        k: int = 5,
        failed_shards=None,
        predicate=None,
    ) -> ShardedReport:
        """Scatter the query; gather local top-k; merge globally.

        Parameters
        ----------
        failed_shards:
            Iterable of shard ids to simulate as failed (timeout/unreachable).
            A failed shard contributes nothing and is named in the report
            — the caller must be able to see the degradation.
        predicate:
            Passed through to every shard (access filtering is global,
            never per-shard: authorization must not depend on topology).
        """
        failed = set(failed_shards or ())
        unknown = failed - set(self._shards)
        if unknown:
            raise ValueError(f"unknown shard ids: {sorted(unknown)}")

        report = ShardedReport(query=query)
        gathered: list = []
        for shard_id in sorted(self._shards):
            if shard_id in failed:
                report.shards_failed.append(shard_id)
                continue
            report.shards_queried += 1
            local = self._shards[shard_id]["index"].search(query, k=k, predicate=predicate)
            for r in local:
                gathered.append((r, self._global_order[id(r.chunk)]))

        if k is None or k <= 0:
            return report
        # Global merge: score descending, ties by global corpus order —
        # deterministic given the same inputs, whatever the shard layout.
        gathered.sort(key=lambda pair: (-pair[0].score, pair[1]))
        report.results = [r for r, _ in gathered[:k]]
        return report
