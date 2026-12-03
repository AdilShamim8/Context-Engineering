# Changelog

All notable changes to this repository are documented here. Dates are ISO. Each entry links the area it touched.

## 2026-12-03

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
