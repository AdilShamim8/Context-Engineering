# Quick Reference — Every Index in the Repo

> One page of links to every index, checker, and command. Bookmark this if you bookmark anything.

| Need | Go to |
|---|---|
| Full curriculum map | [CURRICULUM.md](../CURRICULUM.md) |
| Build status and decisions | [ROADMAP.md](../ROADMAP.md) |
| What changed and when | [CHANGELOG.md](../CHANGELOG.md) |
| Part-by-part orientation | [parts-overview.md](parts-overview.md) |
| Guided CLI walkthrough | [cli-tour.md](cli-tour.md) |
| System architecture | [architecture.md](architecture.md) |
| Setup help | [getting-started.md](getting-started.md) · [troubleshooting.md](troubleshooting.md) |
| FAQ | [faq.md](faq.md) |
| Terminology | [glossary/glossary.md](../glossary/glossary.md) · [quiz](../interview/glossary-quiz.md) |
| Labs (7, all runnable) | [labs/README.md](../labs/README.md) · `cli labs --list` |
| Projects (11) | [projects/README.md](../projects/README.md) |
| Interview prep (23 files) | [interview/README.md](../interview/README.md) |
| Cheatsheets (9) | [cheatsheets/README.md](../cheatsheets/README.md) |
| References with review dates | [references/references.md](../references/references.md) |
| Study aids | [study-log-template.md](study-log-template.md) · [spaced repetition](../interview/spaced-repetition.md) |
| Adversarial fixtures | [datasets/synthetic/attack-corpus.md](../datasets/synthetic/attack-corpus.md) |

## Commands (from the repo root)

```bash
make test          # full suite (or: python -m pytest tests/ -q)
make all-checks    # tests + CLI smoke + links + curriculum
python scripts/check_links.py        # every internal link resolves
python scripts/check_curriculum.py   # CURRICULUM.md ↔ disk
PYTHONPATH=src python -m context_engineering.cli labs --list   # run any lab
```
