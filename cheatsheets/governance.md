# Governance Cheatsheet

> Chapter 26 in decision form. Governance is what makes the rest of the system defensible to auditors, legal, and your future self.

## The four governed artifacts

| Artifact | Governance | Failure without it |
|---|---|---|
| Corpus/manifest | Sources, owners, versions, access, dates | Unverifiable answers |
| System prompt | Versioned config, reviewed, eval-gated | Untraceable behavior changes |
| Golden suite | Versioned with corpus, category-covered | Silent regressions |
| Traces | Structure-only, per-stage, retained per policy | No incident forensics |

## Change management rules

1. **Prompts are code:** version control, diff review, changelog, rollback. A prompt change is a behavior change and runs the suite like any PR.
2. **Corpus changes re-run the suite:** golden cases are versioned with the corpus; ingestion triggers evaluation, not hope.
3. **Model version pinning:** model changes are behavior changes; eval before/after, category-level diff, then roll forward.
4. **Every answer is auditable:** question → trace → evidence (source, version, access) → answer. If any link is missing, the system can't defend itself.

## Roles and responsibilities (say these in interviews)

- Owner per source (who to call when a document is wrong).
- Reviewer per prompt change (not the author alone).
- On-call with runbooks for: stale index, injection incident, refusal spike, quality regression.
- Audit posture: who saw what, when — answerable by query from traces, not investigation.

## The honesty clauses

Governance that isn't tested is theater: each rule above pairs with a test (manifest validation, suite runs on corpus change, trace completeness). And the license-shaped rule for this repo itself: no license yet means no reuse permission — governance starts at home.

## One-line diagnostic

If you cannot reconstruct last Tuesday's answers — what evidence, which versions, whose access — the missing piece is governance, not engineering.
