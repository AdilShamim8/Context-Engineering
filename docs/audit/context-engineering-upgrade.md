# Repository Upgrade Audit — Context Engineering

> Date: 2026-12-17 · Auditor: principal-engineer pass · Baseline commit: `35d0551` (main, 134 commits) · Working branch: `feat/context-engineering-next-generation`
> Method: full read of curriculum, library, tests, labs, projects, datasets, CI, and repo maintenance scripts; all validation commands executed on the baseline checkout.

## 1. Baseline snapshot (verified, not assumed)

| Dimension | Count / result | Source of truth |
|---|---|---|
| Commits on main | 134 (incl. 8 from 3 merged dependabot PRs) | `git rev-list --count origin/main` |
| Chapters | 42 chapter files in 10 parts | `chapters/` + `scripts/check_curriculum.py` (42/42 match) |
| Guided labs | 7 labs; 6 with runnable `experiment.py` | `labs/`, `cli labs --list` |
| Projects | 11 specs (2 beginner, 4 intermediate, 5 advanced, 1 capstone) | `projects/README.md` |
| Interview hub | 30 markdown files | `interview/` |
| Cheatsheets | 13 files (12 sheets + index) | `cheatsheets/` |
| Test files / tests | 26 test modules, **212 tests — all passing** | `python -m pytest tests/ -q` |
| Link integrity | All internal links resolve | `python scripts/check_links.py` |
| Curriculum integrity | Map matches disk 42/42 | `python scripts/check_curriculum.py` |
| Packaging | sdist/wheel build + twine check passed (2026-12-03 session) | `.github/workflows/ci.yml` |
| CI | Green on `35d0551` | GitHub Actions API |
| Open issues / PRs | 0 open at audit time | GitHub API |
| License | **None selected (owner decision)** | `ROADMAP.md` scope decision #1 |

Commands run on baseline: `python -m pytest tests/ -q` (212 passed), `python scripts/check_links.py` (clean), `python scripts/check_curriculum.py` (clean), `python -m unittest discover` (OK, prior session).

## 2. Gap analysis

Severity: **S1** blocks correctness/security · **S2** blocks a capability the mission requires · **S3** learning-experience improvement.

### G1 — Citation validation is substring-based (S1, fix first)

- **Evidence:** `src/context_engineering/evaluation.py`, `evaluate_answer`, line `if not any(source in citation for citation in citations)`. A citation `"hr-remote-work-v999 (fake)"` matches expected source `"hr-remote"` or `"hr-remote-work"`; a *fabricated* ID that happens to contain the expected substring passes; duplicate citations are never detected; citations referencing sources the caller was never authorized to retrieve are never compared against an allowed set. Refusal detection relies on the magic substring `"INSUFFICIENT"` appearing anywhere in the answer text.
- **Fix:** new `citations.py` with canonical ID extraction and a validator (exact doc-ID identity after canonicalization; fabricated/ambiguous/duplicate/cross-tenant detection; explicit abstention contract). `evaluate_answer` gains strict canonical matching plus an optional `authorized_sources` parameter; legacy failure message preserved for the missing-source case.
- **Dependencies:** none (pure addition + one function rewrite).
- **Acceptance tests:** ambiguous prefix IDs, fabricated IDs, duplicate citations, missing evidence, cross-tenant reference, abstention true/false; all 212 existing tests must still pass (golden cases gc-01…gc-14 unchanged).
- **Status:** planned → implemented in this branch (see `citations.py`).

### G2 — No component-level retrieval metrics (S2)

- **Evidence:** no module computes Precision@K, Recall@K, hit rate, MRR, nDCG@K, or unauthorized-retrieval count; `evaluation.py` covers answer-level checks only.
- **Fix:** `metrics.py` with pure, deterministic metric functions + per-run aggregate reports.
- **Acceptance:** hand-computed golden values for each metric, including empty-set behavior (no relevance → defined, not crash).
- **Status:** planned → implemented in this branch.

### G3 — No dense or hybrid retrieval implementation (S2)

- **Evidence:** `retrieval.py` documents an `EmbeddingProvider` boundary but ships only BM25 + RRF; no synthetic embedding fixtures; no dimension validation; no dense index.
- **Fix:** `embeddings.py` — provider protocol, a deterministic clearly-labeled synthetic hashing provider (teaching-only), exact cosine index, dimension validation, and a hybrid path that fuses lexical + dense via the existing `rrf_fuse`.
- **Acceptance:** dimension mismatch raises; deterministic rankings; hybrid fusion beats a lexical-only distractor case in a pinned fixture; every synthetic embedding is labeled synthetic in docs and code.
- **Status:** planned → implemented in this branch.

### G4 — No Agent Skills system (S2)

- **Evidence:** repository teaches progressive disclosure (Ch. 15) but has no `SKILL.md` discovery, metadata validation, skill selection, budget-aware reference loading, or the security boundary (path traversal, untrusted instructions, no auto-execution).
- **Fix:** `skills/` with example skills + `skill_registry.py` (discover → validate frontmatter → select by need → load instructions within token budget; references resolved and confined to the skill directory; selection traced; scripts never executed).
- **Acceptance:** malformed metadata rejected; traversal attempt rejected; selection picks the right skill for a need; budget truncation is reported; malicious fixture (escape attempt) contained.
- **Status:** planned → implemented in this branch.

### G5 — No DSPy learning track (S2)

- **Evidence:** no DSPy integration, no optimization-driven development material, no train/dev/test discipline in the evaluation stack.
- **Fix:** optional adapter behind the existing boundary (import-guarded), a Nimbus QA DSPy program definition, mock/contract tests proving the wiring, and an advanced-track chapter with a reproducible experiment protocol; live-model results explicitly marked **NOT RUN** (no provider credentials in CI).
- **Acceptance:** library imports and full suite passes with DSPy absent; contract tests green; docs state exact run instructions.
- **Status:** planned → implemented in this branch.

### G6 — No executable context-failure laboratory (S2)

- **Evidence:** Ch. 4 teaches failure taxonomy in prose; no runnable fixtures for the twelve failure modes (overflow, distractors, conflict, position, drift, stale memory, fragmentation, missing requirements, poisoning, tool mis-selection, excessive tool output, citation failure).
- **Fix:** `failures.py` — deterministic failure constructors and mitigations with before/after comparisons; a runnable lab harness registered in the CLI.
- **Acceptance:** each failure mode has a fixture, a demonstrated baseline, and a mitigation that measurably changes the outcome; harness exits 0 offline.
- **Status:** planned → implemented in this branch.

### G7 — Learning routes absent from README (S3)

- **Evidence:** README has a quick start but no beginner/intermediate/advanced routing; CURRICULUM.md is ordered but not role-shaped.
- **Fix:** `docs/learning-paths/` with three routes + README quick-start refresh.
- **Status:** planned → implemented in this branch.

### G8 — No source-to-artifact matrix (S3)

- **Evidence:** `references/references.md` lists sources with review dates but does not map source concept → repo coverage → gap → implementation.
- **Fix:** `references/source-map.md` matrix (required by the mission); `references/books.md` documenting the four selected books with **accessibility status** (table-of-contents/public-page level only; no paywall bypass, no redistribution).
- **Status:** planned → implemented in this branch.

### G9 — Scaling experiments absent (S3)

- **Evidence:** no shard partitioning, scatter/gather, global top-k merge, or partial-failure handling anywhere in code or labs.
- **Fix:** deterministic teaching simulator in `retrieval.py` (sharded search with injected shard failure) + lab.
- **Status:** planned → implemented in this branch (simulator, not a production database — limitations documented).

### G10 — Static website absent (S3, optional)

- **Evidence:** no GitHub Pages content. Mission: build only after code and tests pass, minimal dependencies.
- **Fix:** single-file static page `docs/website/index.html` (no build step), linked from README.
- **Status:** planned → implemented in this branch.

### G11 — License undecided (S1 *governance*, owner action)

- **Evidence:** no LICENSE file; ROADMAP scope decision #1 defers to the owner.
- **Fix:** none by agent — flagged. A public repo without a license is **not** licensed for unrestricted reuse; the owner must choose (MIT/Apache-2.0 are common for educational code).
- **Status:** blocked on owner decision (documented, not acted on).

### G12 — Query-side techniques thin (S3)

- **Evidence:** no query decomposition, no parent-child chunk retrieval.
- **Fix:** light implementations in `retrieval.py`/`chunking.py` where they don't destabilize the curriculum; covered in the failure lab + retrieval comparison lab.
- **Status:** planned → implemented in this branch.

## 3. Defects to fix before features

| ID | Defect | Location | Test that pins the fix |
|---|---|---|---|
| D1 | Substring citation matching | `evaluation.py::evaluate_answer` | `test_citations.py` (fabricated/ambiguous/duplicate/cross-tenant) |
| D2 | Magic-substring refusal | `evaluation.py::evaluate_answer` | abstention-contract tests in `test_citations.py` |

## 4. Priority order implemented on this branch

1. G1/D1/D2 citation correctness → 2. G2 metrics → 3. G3 dense/hybrid → 4. G4 skills → 5. G6 failure lab → 6. G5 DSPy → 7. G9 scaling → 8. labs + projects → 9. G7/G8/G10 docs → 10. interview expansion. Existing functionality preserved throughout: every commit keeps the 212-test baseline green.

## 5. Source usage statement

The four named books were used at table-of-contents/public-description level only; no paywall bypass, no downloaded or redistributed book content, no copied diagrams/exercises. All implementations and explanations in this upgrade are original; concepts are cited to their public sources in `references/`. Live-model experiments are implemented but marked NOT RUN where they require provider credentials.
