# Corpus Notes — Nimbus Dynamics (synthetic)

> Reference material for the retrieve-evidence skill. Fictional corpus; all content is synthetic.

## Document families

- `hr-*` — people policies (remote work v1/v2 version pair, vacation v3, compensation bands RESTRICTED)
- `finance-travel-policy` v4 — per-diem, lodging caps, the TRAVEL-4 queue (TRAVEL-3 retired)
- `security-incident-report-2026-07` — RESTRICTED to the security team; authorization pair fixture
- `engineering-deployment-runbook`, `feature-flags-guide`, `api-style-guide` — technical corpora

## Query-vocabulary notes

- Users say "PTO"; the corpus says "vacation" — alias rewrite before any semantic escalation.
- Version conflicts are deliberate teaching fixtures: remote work v1 (3 days) vs v2 (2 days).
- The incident report exists to make access-control refusals *testable*, not just describable.

## Selection hints

- Composite rank (relevance + recency + authority) then dedup — five variants of one policy waste budget (Ch. 11).
- For multi-hop questions, decompose first; retrieve per part; merge with provenance intact.
