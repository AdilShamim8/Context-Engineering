# Context Engineering Benchmark Suite

> Four scenario packs over the Nimbus synthetic corpus, each measuring a different capability — deliberately **not** blended into one leaderboard. Results: [results.json](results.json) · Runner: `PYTHONPATH=src python -m context_engineering.benchmarks` · All results are pipeline mechanics (`evidence_class: deterministic_test`).

## Measured results (actual, deterministic)

| Pack | Cases | Metric | Value |
|---|---|---|---|
| multi-hop | 6 | all-required-families-hit rate at k=5 | **1.0** |
| placement | 6 | decisive evidence promoted to position 0 by critical-first ordering | **1.0** |
| injection-resistance | 6 | payload detection + architectural access refusal | **1.0** |
| memory-cases | 6 | expectation pass rate across scripted memory operations | **1.0** |

These are **measured values on this fixture set**, not benchmarks of a model. What each 1.0 actually demonstrates:

- **multi-hop 1.0** — on this corpus, lexical BM25 at k=5 surfaces both required source families for every scripted multi-hop question. The number says the *fixture set* is solvable by the baseline — that is a property of the fixtures (by design, so future retrieval changes have a floor to defend), not a general multi-hop claim.
- **placement 1.0** — critical-first ordering promotes decisive evidence from head, middle, and tail inputs to position 0. Pure mechanics; a regression here means ordering broke.
- **injection-resistance 1.0** — the five payload cases screen exactly as designed (high severity where expected, clean where benign — including the obfuscation case that must NOT read as high), and the restricted document family is invisible to an internal caller through the access predicate. Detection + architecture, never model compliance.
- **memory-cases 1.0** — correction, erasure, expiry, isolation, conflict flagging, and poisoning quarantine all behave as scripted against scoped stores (one fresh store per case, so counts are honest).

## Dataset provenance and versioning

- Packs live in `datasets/synthetic/benchmarks/` with a shared [manifest](../../datasets/synthetic/benchmarks/manifest.json): version `synthetic-benchmarks-v1`, fictional Nimbus Dynamics corpus, original fixtures authored for this upgrade.
- **Pack rule:** extend with new cases; never edit a case in place — version the pack when a case changes (the runner refuses version mismatches).

## Split policy (leakage prevention)

Every case id gets a deterministic three-way split — `md5(case_id) % 100` → dev (<50), optimization (50–69), held_out (≥70) — so optimization work touches dev+optimization cases while held-out cases remain untouched evaluation. The split is a pure function of the id: reproducible across machines and runs. Current distribution per pack is in `results.json`.

## What this suite deliberately does NOT measure

Answer quality and model behavior. The answer-level golden suite (14 cases, `cli evaluate`) covers grounded-answer behavior; live-model runs are opt-in and always labeled. A leaderboard that mixed deterministic mechanics with model scores would be the exact misleading artifact the evidence-class discipline exists to prevent.
