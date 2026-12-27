"""Research protocol — the discipline the experiments run under (Workstream D).

The mission requires every experiment to record its research question,
hypothesis, configuration, seed, metrics, actual results, failure
examples, limitations, and reproduction command. :class:`ExperimentRecord`
makes that a TYPE, and :func:`validate_record` refuses incomplete
records — a result without its provenance cannot enter the results file.

The evidence-class separation is the load-bearing rule:

- ``DETERMINISTIC_TEST`` — pipeline mechanics measured exactly (token
  counts, coverage, allocation outcomes). Always reproducible offline.
- ``SYNTHETIC_SIMULATION`` — model-behavior claims produced by the
  labeled synthetic attention profile, never by a real model.
- ``LOCAL_MODEL`` / ``EXTERNAL_MODEL`` — real-model runs (opt-in,
  provider-configured; NOT RUN in repository CI).

Deterministic responders and simulations CANNOT establish real-model
context rot or reasoning performance; anything in those evidence
classes says so explicitly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class EvidenceClass(str, Enum):
    DETERMINISTIC_TEST = "deterministic_test"
    SYNTHETIC_SIMULATION = "synthetic_simulation"
    LOCAL_MODEL = "local_model"
    EXTERNAL_MODEL = "external_model"


#: Dataset provenance labels (all fixtures are synthetic; the version
#: string travels with every record).
DATASET_VERSIONS = {
    "fixtures": "synthetic-fixtures-v1",
    "corpus": "synthetic-nimbus-v1",
}

#: The synthetic attention profile's version, so simulation results are
#: traceable to the exact illustrative parameters.
SIMULATION_MODEL_VERSION = "synthetic-attention-profile v1 (U-shape, floor 0.55, illustrative — NOT fit to any real model)"


@dataclass
class ExperimentRecord:
    """One complete, self-describing experiment result."""

    experiment_id: str
    research_question: str
    hypothesis: str
    dataset_version: str
    model_version: str
    configuration: dict = field(default_factory=dict)
    baseline: str = ""
    seed: str = "n/a — fully deterministic"
    sample_size: int = 0
    metrics: dict = field(default_factory=dict)
    results: dict = field(default_factory=dict)
    failure_examples: list = field(default_factory=list)
    limitations: str = ""
    reproduction: str = ""
    evidence_class: str = EvidenceClass.DETERMINISTIC_TEST.value

    def to_dict(self) -> dict:
        return {
            "experiment_id": self.experiment_id,
            "research_question": self.research_question,
            "hypothesis": self.hypothesis,
            "dataset_version": self.dataset_version,
            "model_version": self.model_version,
            "configuration": self.configuration,
            "baseline": self.baseline,
            "seed": self.seed,
            "sample_size": self.sample_size,
            "metrics": self.metrics,
            "results": self.results,
            "failure_examples": self.failure_examples,
            "limitations": self.limitations,
            "reproduction": self.reproduction,
            "evidence_class": self.evidence_class,
        }


def validate_record(record: ExperimentRecord) -> list:
    """Return the list of protocol violations (empty = valid).

    An experiment whose record does not validate does not ship: results
    without hypothesis, limitations, or reproduction commands are
    anecdotes, not evidence.
    """
    problems: list = []
    if not record.experiment_id:
        problems.append("missing experiment_id")
    if not record.research_question:
        problems.append("missing research_question")
    if not record.hypothesis:
        problems.append("missing hypothesis")
    if not record.dataset_version:
        problems.append("missing dataset_version")
    if not record.model_version:
        problems.append("missing model_version")
    if not record.baseline:
        problems.append("missing baseline")
    if record.sample_size <= 0:
        problems.append("sample_size must be positive")
    if not record.metrics:
        problems.append("missing metrics")
    if not record.results:
        problems.append("missing results")
    if not record.limitations:
        problems.append("missing limitations — every experiment has them")
    if not record.reproduction:
        problems.append("missing reproduction command")
    try:
        EvidenceClass(record.evidence_class)
    except ValueError:
        problems.append(f"unknown evidence_class: {record.evidence_class!r}")
    if record.evidence_class == EvidenceClass.SYNTHETIC_SIMULATION.value and "NOT fit" not in record.model_version:
        problems.append(
            "synthetic simulations must label their model as illustrative (NOT fit to any real model)"
        )
    return problems


def assert_valid(record: ExperimentRecord) -> ExperimentRecord:
    """Validate and PASS THROUGH the record — ``return assert_valid(r)`` works."""
    problems = validate_record(record)
    if problems:
        raise ValueError(
            f"experiment {record.experiment_id!r} violates the research protocol: "
            + "; ".join(problems)
        )
    return record
