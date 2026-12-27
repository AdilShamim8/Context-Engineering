# Changelog

All notable changes to this repository are documented here. Dates are ISO. Each entry links the area it touched.

## 2026-12-27 — the research platform upgrade (branch: feat/context-engineering-research-platform)

- **Recovered** the unmerged 53-commit next-generation branch (Phase Zero: no PR had ever been opened; new branch builds on its tip).
- **Added** the context-rot research suite: nine protocol-validated experiments with recorded results and explicit evidence classes — including E2, which documents what a positional profile *cannot* establish (research honesty as a result).
- **Added** the benchmark suite: four deterministic packs, provenance + versioning, three-way dev/optimization/held-out splits, no blended leaderboard.
- **Added** scoped memory (structural user/session isolation, per-scope erasure, exposure counter) and history-free agent handoffs.
- **Added** the local semantic embedding adapter (roadmap objective) and pseudo-relevance query expansion — with the ranking-shift failure mode pinned as a regression test.
- **Added** tool output safety (bounding, validation, wrapping) and recursive trace redaction with statistics; memory poisoning screening with hostile fixtures.
- **Added** the component metadata contract (timestamp, relevance, access scope, selection reason, estimate/exact token provenance) and context debugging views (allocation dump, before/after diff).
- **Added** the eight-playground learning site over recorded engine output, plus authoritative repo statistics (`scripts/repo_stats.py`), project/labs validation, decision-framework interview material, and the spaced-repetition export.
- **Tests** 324 → 449 (plus 24 subtests), all offline and deterministic.

## 2026-12-17 — the next-generation upgrade (branch: feat/context-engineering-next-generation)

- **Fixed** citation validation: exact canonical ID matching replaces substring identity; fabricated, duplicate, ambiguous, and cross-tenant citation IDs are detected; abstention is an explicit contract (`citations.py`, `test_citations.py`).
- **Added** component metrics: P@K, R@K, hit rate, MRR, nDCG@K, unauthorized count; context-level coverage/redundancy/utilization (`metrics.py`).
- **Added** dense + hybrid retrieval: EmbeddingProvider interface, deterministic synthetic provider, cosine index, cached provider, RRF fusion with the lexical baseline (`embeddings.py`).
- **Added** the Agent Skills system: discovery, frontmatter validation, traced selection, budgeted progressive disclosure, path confinement, and six example skills (`skills.py`, `skills/`).
- **Added** the context failure laboratory: twelve failure modes as deterministic fixtures (`failures.py`) with a runnable lab.
- **Added** the DSPy track: signature spec, deterministic program, leakage-refusing splits, opt-in live path — live results NOT RUN by design (`adapters/dspy_track.py`, `docs/advanced-tracks/dspy.md`).
- **Added** the sharded-search simulator: partition, scatter/gather, global merge, visible partial failure (`sharded.py`).
- **Added** labs: failure laboratory, retrieval metrics comparison, sharded retrieval (all registered in the CLI).
- **Added** interview material: DSPy, retrieval-at-scale, agent-skills Q&A; six new design cases.
- **Added** docs: learning routes, CLI tour (prior), architecture (prior), source-to-artifact matrix, books access statement.
- **Tests** 212 → 324 (plus subtests), all offline and deterministic.

## 2026-12-03 (session 2)

- **Added** 5 new labs (17, 24, 27 + runnable harnesses for 07 and 13) and a `labs` CLI subcommand with tests.
- **Added** the interview preparation hub: 23 files — Q&A bank, question pool, 8 design prompts, 2 behavioral banks, scenario banks (40 scenarios), coding challenges, take-home guide, traps, 3 flashcard decks, glossary quiz, chapter map, role matrix, study plans, spaced repetition, final-48-hours, portfolio/salary/manager guides, exercise banks, reading list.
- **Added** 10 cheatsheets (budget, retrieval, security, evaluation, assembly, memory/agents, pipeline, multimodal, governance, debugging, cost, metrics).
- **Added** docs: troubleshooting, FAQ, CLI tour, architecture, parts overview, quick reference, decision log, study log template, contributing-projects.
- **Added** dataset: finance-travel-policy v4 + golden cases gc-13/gc-14 (suite 14/14); synthetic attack corpus for security labs.
- **Added** projects: Cost & Latency Auditor (intermediate), Multi-Tenant Isolation Lab (advanced).
- **Added** glossary terms (47 → 60, alphabetized) and 3 verified references (RAG survey, RRF, DPR).
- **Test suite** 199 → 212 tests; integrity tests for hub/cheatsheets/lab runner.

## 2026-12-03 (session 1)

- **Added** interview preparation hub (`interview/`): concept Q&A bank, system-design walkthroughs, behavioral playbook, self-administered mock with grading rubric, flashcards, and study plans.
- **Added** cheatsheets (`cheatsheets/`): one-page decision references for token budgets, retrieval, security, and evaluation.
- **Added** continuous integration (`.github/workflows/ci.yml`): the test suite on Python 3.10–3.13, CLI smoke checks, a repository-wide Markdown link check, a curriculum-integrity check, and packaging sanity (build + twine).
- **Added** maintenance scripts (`scripts/`): `check_links.py` (internal link integrity), `check_curriculum.py` (CURRICULUM.md ↔ disk consistency).
- **Added** community files: bug-report and feature-request issue templates, a pull-request template with curriculum and evidence checklists, and a code of conduct.
- **Fixed** a broken `CURRICULUM.md` link in the repository audit document.
- **Updated** `README.md` (new sections surfaced) and `ROADMAP.md` (status table extended; the CI suggestion is now done).

## 2026-10-20

- **Initial build.** The full curriculum landed in 16 incremental commits: 39 chapters across 10 parts, the standard-library-only reference library (24 modules), 28 test files (199 tests), the synthetic Nimbus Dynamics corpus with governance manifest, 3 standalone labs, the project portfolio (beginner → capstone), the knowledge-assistant capstone application with CLI (`ask`, `evaluate`), the 12-case golden suite, glossary, dated reference library, and the audit document. See `docs/audit/2026-10-20-audit.md` for the starting-state audit and the build plan.

## Maintenance notes

- Provider-specific claims (tokenizers, caching, API limits) carry *reviewed* dates; re-verify before relying on them (`ROADMAP.md` policy).
- The license remains undecided by owner choice; see `ROADMAP.md` scope decisions.
