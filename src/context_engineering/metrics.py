"""Component-level retrieval and context metrics (evaluation engineering).

Pure, deterministic functions with hand-checkable definitions and explicit
empty-set behavior. These metrics measure *retrieval and context quality*
independently of any model — they run in CI, offline, forever.

Conventions (documented once, honored everywhere):

- ``k`` is clamped to the retrieved list length for precision (P@k divides
  by ``k``, not by the truncated length — a stricter, standard choice).
- An empty relevant set yields ``0.0`` for recall, nDCG, and MRR: a query
  with no relevance judgment earns no credit. This is a convention, not a
  theorem; document it if you change it.
- IDs are compared exactly (same discipline as ``citations.py``).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Retrieval metrics
# ---------------------------------------------------------------------------

def precision_at_k(retrieved: list, relevant: list, k: int) -> float:
    """|retrieved[:k] ∩ relevant| / k."""
    if k is None or k <= 0:
        return 0.0
    top = list(retrieved)[:k]
    hits = sum(1 for r in top if r in set(relevant))
    return hits / k


def recall_at_k(retrieved: list, relevant: list, k: int) -> float:
    """|retrieved[:k] ∩ relevant| / |relevant| (0.0 when relevant is empty)."""
    if not relevant:
        return 0.0
    top = list(retrieved)[: max(k, 0)]
    hits = sum(1 for r in top if r in set(relevant))
    return hits / len(set(relevant))


def hit_rate(retrieved: list, relevant: list, k: int) -> float:
    """1.0 if any of the top-k is relevant, else 0.0."""
    top = list(retrieved)[: max(k, 0)]
    return 1.0 if any(r in set(relevant) for r in top) else 0.0


def mrr(retrieved: list, relevant: list) -> float:
    """Mean reciprocal rank of the first relevant result (0.0 if none)."""
    relevant_set = set(relevant)
    for rank, r in enumerate(retrieved, start=1):
        if r in relevant_set:
            return 1.0 / rank
    return 0.0


def ndcg_at_k(retrieved: list, relevant: list, k: int) -> float:
    """Binary-relevance nDCG@k (0.0 when relevant is empty)."""
    if not relevant:
        return 0.0
    relevant_set = set(relevant)

    def dcg(items: list) -> float:
        return sum(
            (1.0 if item in relevant_set else 0.0) / math.log2(idx + 1)
            for idx, item in enumerate(items, start=1)
        )

    top = list(retrieved)[: max(k, 0)]
    # All ideal gains are 1.0, so IDCG is order-independent for binary
    # relevance: any ordering of the relevant set gives the same value.
    ideal = list(relevant_set)[: max(k, 0)]
    idcg = dcg(ideal)
    if idcg <= 0.0:
        return 0.0
    return dcg(top) / idcg


def unauthorized_retrieval_count(retrieved: list, authorized: list) -> int:
    """How many retrieved IDs were outside the caller's authorized set.

    This is a *security* metric: any value above zero on an authorization
    test is a containment failure, not a quality dip.
    """
    allowed = set(authorized)
    return sum(1 for r in retrieved if r not in allowed)


@dataclass
class RetrievalMetrics:
    """Aggregated retrieval report for one query (or averaged over many)."""

    precision_at_k: float = 0.0
    recall_at_k: float = 0.0
    hit_rate: float = 0.0
    mrr: float = 0.0
    ndcg_at_k: float = 0.0
    unauthorized: int = 0

    def as_dict(self) -> dict:
        return {
            "precision_at_k": round(self.precision_at_k, 4),
            "recall_at_k": round(self.recall_at_k, 4),
            "hit_rate": self.hit_rate,
            "mrr": round(self.mrr, 4),
            "ndcg_at_k": round(self.ndcg_at_k, 4),
            "unauthorized": self.unauthorized,
        }


def evaluate_retrieval(
    retrieved: list, relevant: list, authorized: list | None = None, k: int = 5
) -> RetrievalMetrics:
    """Compute all retrieval metrics for one query."""
    return RetrievalMetrics(
        precision_at_k=precision_at_k(retrieved, relevant, k),
        recall_at_k=recall_at_k(retrieved, relevant, k),
        hit_rate=hit_rate(retrieved, relevant, k),
        mrr=mrr(retrieved, relevant),
        ndcg_at_k=ndcg_at_k(retrieved, relevant, k),
        unauthorized=(
            unauthorized_retrieval_count(retrieved, authorized)
            if authorized is not None
            else 0
        ),
    )


# ---------------------------------------------------------------------------
# Context metrics (selection / budget quality, model-free)
# ---------------------------------------------------------------------------

def evidence_coverage(required_facts: list, evidence_texts: list) -> float:
    """Fraction of required facts present in the selected evidence texts.

    Uses exact substring containment (the same convention as golden-case
    required facts). 1.0 means every required fact reached the context.
    """
    if not required_facts:
        return 0.0
    joined = " ".join(evidence_texts).lower()
    covered = sum(1 for f in required_facts if f.lower() in joined)
    return covered / len(required_facts)


def redundancy_ratio(component_ids: list) -> float:
    """Fraction of selected components that are duplicates of an earlier one."""
    if not component_ids:
        return 0.0
    seen: set = set()
    duplicates = 0
    for cid in component_ids:
        if cid in seen:
            duplicates += 1
        else:
            seen.add(cid)
    return duplicates / len(component_ids)


def token_utilization(tokens_used: int, tokens_available: int) -> float:
    """Used / available; 0.0 when nothing is available (never a crash)."""
    if tokens_available <= 0:
        return 0.0
    return min(1.0, max(0.0, tokens_used / tokens_available))


@dataclass
class ContextMetrics:
    """Aggregated context report for one request."""

    evidence_coverage: float = 0.0
    redundancy: float = 0.0
    token_utilization: float = 0.0
    budget_violations: int = 0
    extra: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "evidence_coverage": round(self.evidence_coverage, 4),
            "redundancy": round(self.redundancy, 4),
            "token_utilization": round(self.token_utilization, 4),
            "budget_violations": self.budget_violations,
        }


def evaluate_context(
    required_facts: list,
    evidence_texts: list,
    component_ids: list,
    tokens_used: int,
    tokens_available: int,
    budget_violations: int = 0,
) -> ContextMetrics:
    return ContextMetrics(
        evidence_coverage=evidence_coverage(required_facts, evidence_texts),
        redundancy=redundancy_ratio(component_ids),
        token_utilization=token_utilization(tokens_used, tokens_available),
        budget_violations=budget_violations,
    )
