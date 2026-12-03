# CLI Tour — The Curriculum in Five Commands

> A guided walk through the reference CLI. Each command demonstrates a part of the discipline; run them in order and read what they print. Assumes `PYTHONPATH=src` (or `pip install -e .`).

## 1. `budget` — allocation under pressure (Part III)

```bash
python -m context_engineering.cli budget
python -m context_engineering.cli budget --total 4096 --reserved-output 1024
```

What to see: the allocation report names every component's fate (included / truncated / dropped) *with a reason*. Try to predict the three-budget story before running: generous, tight, impossible. The drop reasons are the allocator's transparency contract (Chapter 12).

## 2. `inspect` — the assembled request, exactly (Part I, III)

```bash
python -m context_engineering.cli inspect
python -m context_engineering.cli inspect --mark-spans
```

What to see: every component with kind/trust labels, then the exact assembled text with span markers. This is the ground truth of what the model receives — the single most important debugging instrument in the repo (Chapter 4's first diagnostic step, mechanized).

## 3. `ask` — the full request path (Parts II–VI)

```bash
python -m context_engineering.cli ask "How many remote days per week are allowed?"
python -m context_engineering.cli ask "What are the salary bands for engineering level 3?"
python -m context_engineering.cli ask "What are the salary bands for engineering level 3?" --access restricted:hr-confidential
python -m context_engineering.cli ask "How many remote days per week are allowed?" --show-context --show-trace
```

What to see: the same question with different access levels produces an honest refusal versus a cited answer — the authorization pair, live. `--show-trace` prints the per-stage structure (never content): retrieval hits, screening findings, selection decisions, budget outcomes.

## 4. `evaluate` — the golden suite (Part VII)

```bash
python -m context_engineering.cli evaluate
```

What to see: 14 cases across the five categories — ordinary, conflict, no-evidence, authorization pairs, injection adjacency — all passing, offline, deterministically. A failing case names its failure level (missing fact / missing source / forbidden content), which is the diagnosis, not just the score.

## 5. `labs` — run any experiment harness (all parts)

```bash
python -m context_engineering.cli labs --list
python -m context_engineering.cli labs lab-00-first-context-experiment
```

What to see: the full lab catalog and one-command execution. Lab 00 alone demonstrates the curriculum's thesis — the same question answered three ways as context changes, including the confident-and-stale failure.

## After the tour

Each command's chapter ties: `budget` → Ch. 12; `inspect` → Ch. 3–4; `ask` → Ch. 34–35 (built on everything); `evaluate` → Ch. 27–28; `labs` → the lab program. When a command's output surprises you, that surprise is a chapter trying to reach you — follow it.
