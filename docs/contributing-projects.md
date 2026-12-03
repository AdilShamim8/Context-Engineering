# Contributing a New Lab or Project — The Checklist

> The concrete spec for adding a lab or project to this repository, distilled from the ones that shipped. Follow it and review is fast; skip it and review is a rewrite.

## A lab must have

- [ ] `labs/lab-NN-name/README.md` in house format: Objective → Setup → Experiments → Deliverables → Definition of success, with a time estimate and chapter tie-ins.
- [ ] An `experiment.py` runnable harness, deterministic and offline, with **prediction-first constants** at the top (the format all shipped labs use).
- [ ] The harness runs from the repo root (`PYTHONPATH=src python labs/lab-NN-name/experiment.py`) and exits 0.
- [ ] At least one experiment whose likely outcome is *counterintuitive* — a lab where every prediction comes true was scoped too safely.
- [ ] A row in `labs/README.md`'s table (the `labs --list` command and its tests depend on the harness file existing).

## A project spec must have

- [ ] `projects/<tier>/<name>/README.md`: Objective, The system to build (numbered), Deliverables, Definition of success — plus prerequisites (parts/chapters) and which library modules it builds on.
- [ ] A `tests/` extension named (what the learner writes) and the repo artifacts it can verify against.
- [ ] The synthetic-data rule stated or implied: fictional content only, Nimbus or the learner's own invention.
- [ ] A row in `projects/README.md`'s tier table.

## Both must pass

```bash
python -m pytest tests/ -q          # including test_cli_labs and hub tests
python scripts/check_links.py       # your README's links resolve
python scripts/check_curriculum.py  # if you touched chapters
```

## The house style in three sentences

Prediction before execution; every claim resolves to an artifact; the failure modes are the content, not the footnote. If your lab's "surprise" can't be articulated in one sentence, design a sharper experiment. And the anti-goal: no lab that can be completed without running anything.
