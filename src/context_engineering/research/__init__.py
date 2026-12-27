"""The context-rot research suite (Workstream D).

Public entry points:
- :func:`run_all_experiments` — the six experiments, protocol-validated.
- :mod:`.runner` — CLI: execute and persist results JSON.
- :mod:`.protocol` — the evidence-class discipline every record obeys.

See ``docs/research/context-rot.md`` for the research report.
"""

from .protocol import (
    DATASET_VERSIONS,
    SIMULATION_MODEL_VERSION,
    EvidenceClass,
    ExperimentRecord,
    validate_record,
)
from .experiments import (
    ATTENTION_FLOOR,
    run_all_experiments,
    synthetic_attention_weight,
)

__all__ = [
    "ATTENTION_FLOOR",
    "DATASET_VERSIONS",
    "SIMULATION_MODEL_VERSION",
    "EvidenceClass",
    "ExperimentRecord",
    "validate_record",
    "run_all_experiments",
    "synthetic_attention_weight",
]
