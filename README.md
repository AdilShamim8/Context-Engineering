# Context Engineering

A structured, end-to-end learning environment for **Context Engineering** — the discipline of deciding *what information a model sees at inference time*, obtaining it, assembling it safely, observing the result, and improving the system with evidence.

Context Engineering is more than prompt writing. Prompts are one component of context. This repository teaches the whole picture: instructions, conversation history, retrieved evidence, memory, tool definitions, tool results, application state — and the engineering of selection, budgeting, ordering, compression, trust, and evaluation that turns those components into a working system.

## What this repository contains

- **A curriculum** — 39 chapters in 10 parts, from orientation to capstone ([`CURRICULUM.md`](CURRICULUM.md)).
- **Detailed chapter notes** — concepts, diagrams, worked examples, exercises, mastery checklists (`chapters/`).
- **An interview preparation hub** — 23 files: Q&A bank, question pool, 8 design prompts, 2 behavioral banks, 40 scenarios, coding challenges, take-home guide, 3 flashcard decks, mock, study plans, and role matrix (`interview/`).
- **Cheatsheets** — twelve one-page decision references from budgets to metrics (`cheatsheets/`).
- **A reference library** — a first-principles, standard-library-only Python implementation of core components: token estimation, context assembly, budgeting, chunking, retrieval, memory, security screening, evaluation (`src/context_engineering/`).
- **Hands-on labs** — 7 guided labs, five with runnable experiment harnesses, plus a `labs` CLI runner (`labs/`).
- **A project portfolio** — 11 projects from beginner to capstone, all runnable locally without paid APIs (`projects/`).
- **A synthetic dataset** — the fictional *Nimbus Dynamics* corporate knowledge base, which evolves across the entire curriculum (`datasets/synthetic/`).
- **A test suite** — unit, integration, and evaluation tests, all deterministic (`tests/`), run on every push by CI (`.github/workflows/ci.yml`).
- **An Agent Skills system** — SKILL.md discovery, validation, traced selection, budget-aware progressive disclosure, and a hardened security boundary (`skills/`, `src/context_engineering/skills.py`).
- **Dense and hybrid retrieval** — an EmbeddingProvider interface, a deterministic synthetic provider, exact cosine search, and RRF fusion with the lexical baseline (`src/context_engineering/embeddings.py`).
- **A sharded-search simulator** — scatter/gather, global top-k merge, and visible partial-shard failure, teaching the statistics of scale (`src/context_engineering/sharded.py`).
- **A context failure laboratory** — all twelve failure modes as runnable fixtures with mitigations (`src/context_engineering/failures.py`).
- **Component-level metrics** — Precision@K, Recall@K, hit rate, MRR, nDCG@K, plus context metrics, with hand-computed tests (`src/context_engineering/metrics.py`).
- **An optional DSPy track** — signatures, deterministic program baseline, leakage-refusing splits, and an opt-in live path (`src/context_engineering/adapters/dspy_track.py`, [advanced track](docs/advanced-tracks/dspy.md)).
- **A context-rot research suite** — nine protocol-validated experiments (placement, length boundary, noise, compression, selection, long-horizon, resume, memory lifecycle, handoff) with recorded results and honest evidence classes (`src/context_engineering/research/`, [report](docs/research/context-rot.md)).
- **A benchmark suite** — four deterministic scenario packs (multi-hop, placement, injection-resistance, memory) with provenance, versioning, and three-way splits (`src/context_engineering/benchmarks.py`, [report](docs/benchmarks/benchmark-suite.md)).
- **Scoped memory and handoffs** — structural user/session isolation, per-scope erasure, and history-free agent handoffs (`memory.py`, `handoff.py`).
- **A local semantic embedding adapter** — corpus-learned TF-IDF with co-occurrence smoothing, plus pseudo-relevance query expansion (`adapters/local_semantic.py`, `retrieval.py`).
- **Tool output safety and recursive redaction** — bounded/wrapped/validated tool results and trace redaction with statistics (`tool_safety.py`, `redaction.py`).
- **An interactive learning site** — eight playgrounds over recorded engine output, responsive and honestly labeled (`docs/website/`).

## Quick start

```bash
git clone https://github.com/AdilShamim8/Context-Engineering.git
cd Context-Engineering

# Run the full test suite (no dependencies needed; Python 3.10+)
python -m unittest discover

# Make the library importable (pick one):
pip install -e .                       # recommended: enables the CLI everywhere
export PYTHONPATH=src                  # or run everything with PYTHONPATH=src

# Explore how a component bundle allocates under budget pressure
python -m context_engineering.cli budget

# Inspect exactly what context gets assembled for a question
python -m context_engineering.cli inspect

# Ask the capstone assistant a question (fully offline)
python -m context_engineering.cli ask "How many remote days per week are allowed?"

# Run the evaluation suite
python -m context_engineering.cli evaluate
```

Full setup instructions, including troubleshooting: `docs/getting-started.md`.

**New to the repository?** Pick a [learning route](docs/learning-paths/learning-routes.md) — beginner, intermediate, or advanced — or jump to the [five-minute tour](docs/cli-tour.md).

## Curriculum map

| Part | Theme | Chapters |
|---|---|---|
| 0 | Orientation, prerequisites, environment | 0.1–0.3 |
| I | Foundations: the discipline, tokens, anatomy of context, diagnosis | 1–4 |
| II | Knowledge sources, ingestion, chunking, retrieval, provenance | 5–9 |
| III | Lifecycle, selection, budgeting, ordering, compression, caching | 10–16 |
| IV | Conversation history, persistent memory, state | 17–19 |
| V | Tools, multi-step agents, multi-agent isolation, multimodal | 20–23 |
| VI | Prompt injection, privacy, governance | 24–26 |
| VII | Evaluation, test-driven practice, observability | 27–29 |
| VIII | Reliability, performance, deployment, comparisons | 30–33 |
| IX | Reference implementation and capstone projects | 34–39 |

Details, prerequisites, and completion criteria: [`CURRICULUM.md`](CURRICULUM.md). Build status: [`ROADMAP.md`](ROADMAP.md).

## Repository structure

```text
Context-Engineering/
├── README.md              ← you are here
├── CURRICULUM.md          ← full curriculum specification
├── ROADMAP.md             ← status and maintenance decisions
├── CONTRIBUTING.md         ← how to contribute
├── CODE_OF_CONDUCT.md     ← community standards
├── SECURITY.md            ← security policy
├── docs/                  ← getting started, prerequisites, guides, audit
├── chapters/              ← chapter notes, organized by part
├── interview/             ← interview prep: Q&A bank, design, behavioral, mocks, flashcards
├── cheatsheets/           ← one-page decision references
├── labs/                  ← guided labs with solutions
├── projects/              ← portfolio projects (beginner → capstone)
├── src/context_engineering/ ← the reference library
├── tests/                 ← unit, integration, and evaluation tests
├── datasets/synthetic/    ← the Nimbus Dynamics corpus (fictional)
├── glossary/              ← terminology
├── references/            ← curated sources with review dates
└── scripts/               ← maintenance helpers (link + curriculum checks)
```

## Preparing for interviews

The [`interview/`](interview/README.md) hub converts the curriculum into interview readiness: a [42-question concept bank](interview/qa-bank.md) with model answers grounded in this repo's code, [three system-design walkthroughs](interview/system-design.md) with scoring rubrics, a [behavioral playbook](interview/behavioral.md) of STAR stories, a [self-administered mock](interview/mock-interview.md), [flashcards](interview/flashcards.md) for the final 48 hours, and [study plans](interview/study-plans.md) from one day to one month. The [`cheatsheets/`](cheatsheets/README.md) compress each part into one-page decision references for fast revision.

## Companion repositories

This repository is part of a learning ecosystem. Scope boundaries are deliberate:

- **Prompt writing** (instructions, examples, prompt patterns) → [`Prompt-Engineering`](https://github.com/AdilShamim8/Prompt-Engineering)
- **The overall GenAI engineering journey** (12-rung ladder, RAG, agents, evals, production) → [`GenAI-Roadmap-with-Notes-and-Projects`](https://github.com/AdilShamim8/GenAI-Roadmap-with-Notes-and-Projects)
- **Context Engineering in depth** (this repository) → construction, management, evaluation, security, and operation of context-aware systems.

## Intended audience

Engineers and technical learners who want to move beyond prompt tricks and build reliable, inspectable, evaluated context systems. Minimum background: comfortable Python, JSON, and basic HTTP/API ideas — see `docs/prerequisites.md` for a self-assessment checklist.

## Contributing, security, and license

- Contributions: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Community standards: [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md)
- Reporting security issues: [`SECURITY.md`](SECURITY.md)
- **License: not yet chosen.** No license file exists; choosing one is an owner decision (see `docs/audit/2026-10-20-audit.md`). Until then, default copyright applies.
