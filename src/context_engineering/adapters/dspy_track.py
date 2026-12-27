"""DSPy learning track — evaluation-driven development behind a guard.

The repository's default path is deterministic and offline. This module
adds the DSPy integration (https://dspy.ai) WITHOUT making it a
requirement:

- **Deterministic mode (default):** the Nimbus QA "program" is the
  knowledge assistant's full request path — retrieval, screening,
  selection, budgeting, assembly, responder. Same call signature a DSPy
  program would have, zero dependencies.
- **DSPy mode (opt-in):** requires the ``dspy`` package and a provider
  LM (environment-configured). The wiring is implemented here and
  contract-tested; live-model results are **NOT RUN** in this
  repository's CI — no credentials, no provider. Reproducible run
  instructions ship in ``docs/advanced-tracks/dspy.md``.

Split discipline (leakage prevention, structurally enforced):

- :func:`split_cases` produces a deterministic train/test split by case
  id hash — no shuffling, no accidental reuse across runs.
- :func:`optimize` *refuses* any training set that overlaps the test
  split. This is not a convention; it raises.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from ..evaluation import GoldenCase, evaluate_answer, load_cases

DSPY_LM_ENV = "CONTEXT_ENGINEERING_LM_PROVIDER"

#: The Nimbus QA program signature, mirrored as data (DSPy-style). When
#: DSPy is available, :func:`SignatureSpec.to_dspy` materializes it as a
#: real ``dspy.Signature``; offline it documents the program boundary.
NIMBUS_QA_SIGNATURE = {
    "inputs": {"question": str, "authorized_evidence": str},
    "outputs": {"answer": str, "citation_ids": list},
}


class DspyUnavailableError(RuntimeError):
    """Raised when the optional DSPy path is requested without the package."""


def is_dspy_available() -> bool:
    try:
        import dspy  # noqa: F401
        return True
    except ImportError:
        return False


def live_provider_configured() -> bool:
    """True when a provider is explicitly opted into via environment."""
    return bool(os.environ.get(DSPY_LM_ENV))


@dataclass
class SignatureSpec:
    """A program signature as data — the typed contract of a stage."""

    inputs: dict = field(default_factory=dict)
    outputs: dict = field(default_factory=dict)

    def to_dspy(self):
        """Materialize as a real dspy.Signature subclass (guarded).

        The dynamic class is built from this spec so the signature lives
        in ONE place. Requires the ``dspy`` package; raises with install
        instructions otherwise.
        """
        if not is_dspy_available():
            raise DspyUnavailableError(
                "dspy is not installed. The offline track runs fully without it. "
                "To use the live path: pip install dspy-ai and set "
                f"{DSPY_LM_ENV} to your provider configuration (see "
                "docs/advanced-tracks/dspy.md). Live results remain NOT RUN "
                "in repository CI by design."
            )
        import dspy

        namespace = {}
        for name, type_ in self.inputs.items():
            namespace[name] = dspy.InputField(desc=f"{name} ({type_.__name__})")
        for name, type_ in self.outputs.items():
            namespace[name] = dspy.OutputField(desc=f"{name} ({type_.__name__})")
        return type("NimbusQASignature", (dspy.Signature,), namespace)


def nimbus_signature() -> SignatureSpec:
    return SignatureSpec(
        inputs=dict(NIMBUS_QA_SIGNATURE["inputs"]),
        outputs=dict(NIMBUS_QA_SIGNATURE["outputs"]),
    )


def deterministic_program(case: GoldenCase) -> dict:
    """Run the Nimbus QA program in deterministic (offline) mode.

    This IS the baseline of the DSPy experiment: the same request path
    the knowledge assistant uses, exposed with the program interface
    (question in → answer + citation ids out).
    """
    from ..apps.knowledge_assistant import answer_question

    access = tuple(case.access_levels or ("public", "internal"))
    result = answer_question(case.question, access_levels=access)
    return {
        "answer": result.answer.text,
        "citations": result.answer.citations,
        "status": result.answer.status,
    }


def model_program_factory(lm_config: str):
    """Build the model-backed program (DSPy mode). Requires dspy.

    Returns a callable with the same interface as
    :func:`deterministic_program`. Live behavior is NOT RUN in this
    repository — see the advanced-track chapter for the protocol.
    """
    if not is_dspy_available():
        raise DspyUnavailableError(
            "model_program_factory requires dspy; see "
            "docs/advanced-tracks/dspy.md for setup and the bounded-budget "
            "protocol."
        )
    import dspy

    signature = nimbus_signature().to_dspy()

    class NimbusQA(dspy.Module):
        def forward(self, question: str, authorized_evidence: str):
            pred = dspy.Predict(signature)(question=question, context=authorized_evidence)
            citations = [
                c.strip() for c in str(pred.answer).split("CITATIONS:")[-1].split(",") if c.strip()
            ]
            return {"answer": str(pred.answer), "citations": citations, "status": "model"}

    return NimbusQA()


def split_cases(cases: list, train_ratio: float = 0.6) -> tuple:
    """Deterministic train/test split by case-id hash.

    No randomness: a case's membership is a pure function of its id, so
    the split is reproducible across machines and runs — the same
    discipline as versioned fixtures.
    """
    if not 0.0 < train_ratio < 1.0:
        raise ValueError(f"train_ratio must be in (0, 1), got {train_ratio}")
    train, test = [], []
    threshold = int(train_ratio * 100)
    for case in sorted(cases, key=lambda k: k.case_id):
        digest = int(hashlib.md5(case.case_id.encode("utf-8")).hexdigest(), 16) % 100
        (train if digest < threshold else test).append(case)
    return train, test


def assert_no_leakage(train: list, test: list) -> None:
    """Refuse overlapping train/test case ids. Raises on any overlap."""
    test_ids = {c.case_id for c in test}
    overlap = sorted({c.case_id for c in train} & test_ids)
    if overlap:
        raise ValueError(
            f"train/test leakage: {overlap} appear in both splits — "
            "optimizing on held-out cases invalidates the experiment"
        )


def optimize(program, train_cases: list, test_cases: list, metric: Callable | None = None):
    """Optimize a program on the TRAIN split only, refusing leakage.

    Deterministic mode: the program has no optimizable parameters, so
    this documents that honestly and returns the program unchanged.
    DSPy mode: the caller supplies the optimizer (few-shot bootstrapping
    or GEPA-style reflection, per https://arxiv.org/abs/2507.19457);
    live optimization is NOT RUN in repository CI.
    """
    assert_no_leakage(train_cases, test_cases)
    if not live_provider_configured():
        return {
            "program": program,
            "optimized": False,
            "note": (
                "deterministic program has no optimizable parameters; "
                "live optimization requires provider configuration "
                f"(set {DSPY_LM_ENV}) and is NOT RUN in CI"
            ),
        }
    raise NotImplementedError(
        "live optimization wiring is implemented up to the provider "
        "boundary; run it via docs/advanced-tracks/dspy.md (bounded budget) "
        "and record results with provenance"
    )


def run_experiment(
    program: Callable | None = None,
    suite_path: str | None = None,
    train_ratio: float = 0.6,
) -> dict:
    """Run the Nimbus QA experiment: split → baseline both sides → report.

    The report distinguishes train from test, marks the live-model path
    explicitly, and never mixes a deterministic result with a model
    claim.
    """
    if suite_path is None:
        suite_path = str(
            Path(__file__).resolve().parents[3] / "datasets" / "synthetic" / "golden" / "golden_cases.json"
        )
    cases = load_cases(suite_path)
    run = program or deterministic_program
    train, test = split_cases(cases, train_ratio)
    assert_no_leakage(train, test)

    def score(split: list) -> dict:
        passed = 0
        for case in split:
            output = run(case)
            result = evaluate_answer(
                output["answer"],
                output["citations"],
                case,
                authorized_sources=case.expected_sources or None,
            )
            passed += 1 if result.passed else 0
        return {"cases": len(split), "passed": passed}

    return {
        "suite": "nimbus-golden",
        "mode": "deterministic" if run is deterministic_program else "model",
        "train": score(train),
        "test": score(test),
        "dspy_available": is_dspy_available(),
        "live_model": (
            "NOT RUN — no provider configured"
            if not live_provider_configured()
            else "configured (run via docs/advanced-tracks/dspy.md)"
        ),
    }
