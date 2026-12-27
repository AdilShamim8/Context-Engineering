# Roadmap and Build Status

This file tracks what exists, what is planned, and what comes next. The curriculum itself is specified in [`CURRICULUM.md`](CURRICULUM.md); this page records execution status and maintenance decisions.

## Current status (updated 2026-12-03)

| Area | Contents | Status |
|---|---|---|
| Part 0 — Orientation | Chapters 0.1–0.3, Lab 00 (first context experiment) | Complete |
| Part I — Foundations | Chapters 1–4, glossary, reference library | Complete |
| Part II — Knowledge & Retrieval | Chapters 5–9, synthetic corpus, chunking + retrieval + provenance code | Complete |
| Part III — Construction | Chapters 10–16, selection + compression + pipeline code | Complete |
| Part IV — Memory & State | Chapters 17–19, history + memory code | Complete |
| Part V — Tools & Agents | Chapters 20–23, tools + orchestrator code | Complete |
| Part VI — Security | Chapters 24–26, security code, security test lab | Complete |
| Part VII — Evaluation | Chapters 27–29, evaluation + observability code, golden suite | Complete |
| Part VIII — Production | Chapters 30–33, hardened pipeline | Complete |
| Part IX — Capstone | Chapters 34–39, knowledge assistant application, project portfolio | Complete |
| Projects | Beginner (2), intermediate (3), advanced (3), capstone (1+) | Complete |
| Labs | 3 standalone labs + chapter-embedded lab work across Parts II–VI | Complete |
| Interview prep | `interview/`: Q&A bank (42 questions), 3 system-design walkthroughs, behavioral playbook, mock with rubric, 68 flashcards, study plans | Complete |
| Cheatsheets | `cheatsheets/`: token/budget, retrieval, security, evaluation decision sheets | Complete |
| CI | `.github/workflows/ci.yml`: tests (Python 3.10–3.13), link check, curriculum check, packaging sanity | Complete |
| Maintenance scripts | `scripts/`: `check_links.py`, `check_curriculum.py` | Complete |
| Community | Issue templates (bug, feature), PR template, code of conduct | Complete |

## Upgrade: context-engineering-next-generation (2026-12-17)

Tracked in `docs/audit/context-engineering-upgrade.md`; branch `feat/context-engineering-next-generation`. Implemented: canonical citation validation (fix), retrieval + context metrics, dense/hybrid retrieval behind an EmbeddingProvider, Agent Skills registry with security fixtures, the context failure laboratory, the sharded-search simulator, the optional DSPy track (offline-first, live results NOT RUN), three new labs, interview expansion, learning routes, and the source-to-artifact matrix. Test suite: 212 → 324+ tests, all deterministic and offline.

## Research platform upgrade (2026-12-27) — feat/context-engineering-research-platform

Built on the recovered next-generation branch. Status of the original five planned iterations: **local semantic retrieval adapter — DONE** (`adapters/local_semantic.py`, corpus-learned, offline); **expanded interview preparation — DONE** (35 files: decision frameworks, retrieval-scale, skills, DSPy Q&A, design cases II, spaced-repetition export); **licensing decision — DOCUMENTED** (`docs/audit/licensing-decision.md`; owner approval still required); **deeper chapter examples — DELIVERED AS RESEARCH** (nine protocol-validated experiments replace static examples with executable ones); **model-backed exercise pack — WIRED, NOT RUN** (provider paths implemented and contract-tested; live runs are opt-in by design).

New capabilities: context-rot research suite, benchmark suite with three-way splits, scoped memory with per-user erasure, agent handoffs, tool output safety, recursive redaction, component metadata contract, context debugging views, query expansion, DSPy context-selection program, and the eight-playground learning site. Validation: 449 tests green, 9/9 labs runnable, 16 project specs surface-validated (`docs/validation/labs-and-projects.md`).

## Deliberate scope decisions

1. **No license yet.** A license is a legal decision that belongs to the repository owner and is not added silently (see `docs/audit/2026-10-20-audit.md`). MIT or Apache-2.0 are common choices for educational code. Until resolved, others have no formal permission to reuse the content.
2. **Standard-library-first implementation.** All core teaching code runs on plain Python 3.10+ with zero third-party dependencies, so every chapter is reproducible offline. Optional adapters (exact tokenizers, embedding providers) are isolated behind interfaces.
3. **Deterministic-first.** Every concept that can be demonstrated without a model API is demonstrated without one. Model-dependent exercises exist but are clearly marked optional.
4. **Provider claims are dated.** Provider-specific capabilities (prompt caching, tokenizer specifics, API limits) change frequently; they are taught as concepts with a verify-before-rely note rather than frozen API claims.

## Suggested next iterations

Ordered by learning value; each is a self-contained contribution:

1. **Model-backed exercise pack** — an optional module wiring the deterministic responder's interface to a real provider behind the existing boundary, so the same labs can run against a live model.
2. **Semantic retrieval adapter** — implement the `EmbeddingProvider` interface with a local embedding model and rerun Part II labs to compare lexical vs. semantic retrieval on the same corpus.
3. **Deep-dive chapter expansions** — community-contributed worked examples per chapter (see `CONTRIBUTING.md`).
4. **Interview hub growth** — more design prompts (fine-tuning vs. RAG cost modeling, multi-tenant isolation), a spaced-repetition export for the flashcards, and company-specific question pools as they are collected.
5. **License decision** — owner action item; unblocks broad reuse.

## Maintenance policy

- Content that makes a technical claim about a changing API carries a *reviewed* date. Claims older than six months should be re-verified before being relied on.
- The synthetic corpus is fictional. Never replace it with real documents or user data.
- Security reports follow `SECURITY.md`, not GitHub issues.
