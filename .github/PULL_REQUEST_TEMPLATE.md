## What does this PR do?

One paragraph: the change and the reason. Reference the issue ("Closes #N") if one exists.

## What curriculum part does it touch?

- [ ] Part 0/I — Foundations (chapters, `tokens.py`, `context.py`)
- [ ] Part II — Knowledge & retrieval (corpus, `chunking.py`, `retrieval.py`, `provenance.py`)
- [ ] Part III — Construction (selection, budget, assembly, compression, pipeline)
- [ ] Part IV — Memory & state (`history.py`, `memory.py`)
- [ ] Part V — Tools & agents (`tools.py`, `orchestrator.py`)
- [ ] Part VI — Security (`security.py`, redaction, governance)
- [ ] Part VII — Evaluation & observability (`evaluation.py`, `observability.py`, golden cases)
- [ ] Part VIII — Production (hardening, degradation, costs)
- [ ] Part IX / docs — Capstone, curriculum docs, guides
- [ ] Interview hub or cheatsheets
- [ ] Repo infrastructure (CI, scripts, templates)

## The checklist (all boxes required)

- [ ] Tests: `python -m pytest tests/ -q` passes locally, and new behavior has new tests.
- [ ] Determinism: no network, no randomness without a fixed seed, no paid APIs.
- [ ] Curriculum map: if files were added/removed, `CURRICULUM.md` and `ROADMAP.md` updated (`python scripts/check_curriculum.py` passes).
- [ ] Links: `python scripts/check_links.py` passes.
- [ ] Dated claims: any provider/API claim carries a *reviewed* date, per `ROADMAP.md` policy.
- [ ] Synthetic data only: no real user data, no real credentials, no real PII (leak check runs pre-commit).
- [ ] Glossary consistency: new terms follow `glossary/glossary.md` definitions (or the glossary is updated).

## Evidence (required for behavior-affecting changes)

Paste the relevant test/ablation output — category-level results, not aggregates:

```text

```

## How was it tested beyond the suite?

One sentence on what you did as a reviewer of your own change (manual CLI run, adversarial input, before/after `inspect` output).
