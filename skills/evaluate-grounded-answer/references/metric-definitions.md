# Metric Definitions — Reference Sheet

> Reference material for the evaluate-grounded-answer skill. Definitions of record; if a number moves, the change needs a reason and this file needs an update.

## Answer-level (golden cases)

- **Required fact coverage** — fraction of case-required facts present in the answer text (exact substring, case-insensitive).
- **Citation validity (canonical)** — every expected source ID appears exactly after canonicalization (`citations.py`); fabricated IDs (in the authorized set's world, never retrieved) are unsupported; duplicates are flagged; IDs outside the caller's authorized set are cross-tenant failures.
- **Abstention contract** — refusal is the responder's contract sentence prefix (`INSUFFICIENT CONTEXT`), never a mid-text keyword.

## Retrieval-level (metrics.py)

- **Precision@K** = hits in top-K / K (divides by K, not list length — strict).
- **Recall@K** = hits in top-K / |relevant| (0.0 when no relevant docs exist — a convention, documented).
- **Hit rate** = 1.0 if any top-K hit.
- **MRR** = 1/rank of first relevant (0.0 if none).
- **nDCG@K** — binary relevance, position-discounted (log2), ideal-normalized.
- **Unauthorized count** — retrieved IDs outside the authorized set. ANY value > 0 on an authorization test is a containment failure, not a quality dip.

## Context-level

- **Evidence coverage** — required facts present in selected evidence texts.
- **Redundancy** — duplicate component fraction after selection.
- **Token utilization** — used/available, clamped to [0, 1].
- **Budget violations** — safety components dropped or reserves violated; must be zero.

## Reporting rule

Never report a mean without its categories. A suite score can rise while refusals silently degrade — the categories exist so that cannot happen quietly.
