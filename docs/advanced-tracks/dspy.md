# Advanced Track — DSPy: Evaluation-Driven Program Development

> Tier: Advanced · Prerequisites: Parts II–VII (retrieval, evaluation especially) · Optional dependency: `dspy` (the repository runs fully without it)
> Implementation: `src/context_engineering/adapters/dspy_track.py` · Tests: `tests/unit/test_dspy_track.py` (offline contract tests)

## What problem DSPy solves

Prompt writing treats the instruction layer as handcrafted text; DSPy treats a language-model program as a **system you declare and optimize** (Adeel et al.: https://arxiv.org/abs/2507.19457 for the reflection-based optimizer line; library: https://dspy.ai, https://github.com/stanfordnlp/dspy). Instead of guessing prompts, you:

1. **Declare the signature** — typed inputs/outputs for each program stage.
2. **Run an evaluation** with a metric you trust (golden cases).
3. **Optimize the program on the TRAIN split** — few-shot example selection, instruction refinement — and measure on held-out cases.

That is the same evaluation-driven loop this curriculum teaches (Chapters 27–28), with the optimization step mechanized.

## The Nimbus QA program, in one place

```python
from context_engineering.adapters.dspy_track import run_experiment

report = run_experiment()   # offline, deterministic baseline
```

The program signature (declared as data, materialized as a `dspy.Signature` when the package exists):

| Field | Type | Notes |
|---|---|---|
| `question` | input, str | the user's question |
| `authorized_evidence` | input, str | assembled, access-filtered evidence |
| `answer` | output, str | grounded answer or explicit abstention |
| `citation_ids` | output, list | canonical source IDs (validated by `citations.py`) |

**Deterministic mode (default):** the program is the knowledge assistant's full request path — retrieval → screening → selection → budgeting → assembly → responder. `run_experiment()` splits the 14 golden cases deterministically (hash of case id, no randomness), runs both splits, and reports.

## The experiment protocol (run it yourself)

1. **Baseline (offline, always):** `run_experiment()` — deterministic program, both splits. In this repository: 14/14 across the split (the same pipeline `cli evaluate` runs; this pins the program boundary).
2. **Model program (opt-in):** install `pip install dspy-ai`, configure a provider, set `CONTEXT_ENGINEERING_LM_PROVIDER` to a descriptor of your configuration, and use `model_program_factory(...)` — same interface, model-backed forward pass.
3. **Optimize on train only:** `optimize(program, train, test)` — structurally refuses leakage (`assert_no_leakage` raises on any overlap). Choose the optimizer by budget:
   - **Few-shot bootstrapping** — cheap, good first step; selects demonstrations from train.
   - **GEPA-style reflection** (https://arxiv.org/abs/2507.19457) — more expensive; iteratively rewrites instructions against metric feedback.
4. **Held-out measurement:** re-run the test split ONLY after optimization completes; record scores, latency, tokens, and cost where available.

## Rules that keep the experiment honest

- **Leakage is structurally refused**, not a convention: optimizing on held-out cases invalidates the result, so the API raises.
- **No hardcoded expected answers** — the metric is `evaluate_answer` against golden cases, never the answer text baked into a prompt.
- **Bounded budgets** — live runs are yours to fund; the repository marks every live-model result **NOT RUN** (see the status table below).
- **Deterministic splits** — case membership is a pure function of the case id; runs are reproducible.

## Status table (do not trust vibes; read this)

| Path | Status | Where |
|---|---|---|
| Deterministic program + split + report | **Implemented and verified offline** | `adapters/dspy_track.py`, contract tests |
| DSPy signature materialization | Implemented; **live behavior NOT RUN** (package absent in CI) | `SignatureSpec.to_dspy` |
| Model-backed program | Implemented to the provider boundary; **NOT RUN** | `model_program_factory` |
| Optimization (few-shot / GEPA) | Wiring + refusal guards; **NOT RUN** | `optimize` |

Live results belong in your own runs with provenance (provider, model version, date, budget); the repository ships the protocol, not fabricated numbers.

## Reading list (public sources)

- DSPy documentation and examples: https://dspy.ai · https://github.com/stanfordnlp/dspy
- GEPA: https://arxiv.org/abs/2507.19457
- The evaluation discipline this track builds on: Chapters 27–28 of this curriculum; **AI Engineering** (Huyen), ch. 5 evaluation methodology (see `references/books.md` for access status).

## Exercise

Run the offline experiment (`run_experiment()`), then change `train_ratio` to 0.2. Which split's pass count changes, and why is the *fraction* unchanged? Predict before running — that is the split discipline becoming yours.
