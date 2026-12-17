---
name: audit-source-freshness
description: Audit corpus freshness and version governance — effective dates, superseded documents, stale postures, and rebuild triggers.
when_to_use: when answers might be stale, after corpus updates, or when preparing a governed corpus for production use.
version: 1
---

# Audit Source Freshness

## Purpose

Stale evidence produces confident, citable, WRONG answers (Lab 00's scenario 3). This skill audits the corpus so staleness is caught by query, not by incident.

## Procedure

1. Load the manifest (`datasets/synthetic/corpus/manifest.json`): every document needs `effective_date`, `version`, `status`/supersession linkage, `access`, and `owner`.
2. Check the invariants: superseded documents never answer; conflicts resolve to current; every current doc has a resolvable owner.
3. Classify postures: fresh (<90d), aging (90–180d, flag), stale (>180d, refuse or banner for governed domains).
4. Verify the rebuild trigger: corpus mutation → index + answer caches invalidated, keyed on corpus version. THE #1 stale-answer bug is a missing trigger (Ch. 9, 16).
5. Record the audit: date, corpus version, findings, and the golden cases that pin the findings.

## Failure modes

- "The document was updated but answers didn't change" — check version-selection keys and cache keys include corpus version.
- Freshness theater — a reviewed date nobody re-verifies; anything older than six months gets re-checked (repository policy).

## Verification

```bash
python scripts/check_curriculum.py   # governance analog: map vs disk
PYTHONPATH=src python -m context_engineering.cli evaluate  # version-pair cases green
```

The golden suite's conflict cases (gc-01, gc-14) are the freshness contract, executable.
