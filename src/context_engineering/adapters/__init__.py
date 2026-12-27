"""Optional adapter packages.

The core library is standard-library-only by design. Adapters integrate
external systems behind guarded imports: the offline learning path and CI
must never require them (the deterministic implementations are the
default; adapters are additive).
"""

from . import dspy_track  # noqa: F401  (re-export for convenience)
