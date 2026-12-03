# Decision Log — Architectural Choices and Their Reasons

> The significant design decisions in one place, in the spirit of architecture decision records. Each entry: context → decision → consequence.

## D1. Standard library only
**Context:** Teaching repo; learners arrive with plain Python. **Decision:** zero runtime dependencies; optional integrations behind interfaces. **Consequence:** every mechanism is readable/modifiable; some production conveniences (exact tokenizers, vector indexes) are exercises rather than defaults.

## D2. Deterministic responder instead of a model call
**Context:** Tests and labs must be reproducible and free. **Decision:** `sim.py` answers from assembled context by rules; the model boundary is an interface. **Consequence:** the full suite runs offline in <1s; model-dependent quality is explicitly out of instrument scope (and Chapter 35 covers what re-validates when a real model is wired in).

## D3. Access control as a pre-ranking predicate
**Context:** Restricted documents must never reach unauthorized context. **Decision:** filtering happens before scoring, fail-closed. **Consequence:** no score threshold can leak; authorization pairs in the golden suite pin it end-to-end.

## D4. Supersession by filter, not ranking
**Context:** Lexical scores can rank a superseded version above the current one (Lab 17 shows the memory analog). **Decision:** current-version selection is structural. **Consequence:** version correctness never depends on ranking luck.

## D5. Traces carry structure, never content
**Context:** Debugging needs visibility; logs leak. **Decision:** counts, decisions, timings, ids only. **Consequence:** traces are shareable by default; content logging would be an explicit, audited exception.

## D6. Golden cases assert behavior, not wording
**Context:** String-equality on answers is brittle and circular. **Decision:** required facts, expected sources, forbidden content — with forbidden meaning *misattribution*, not mere mention (gc-14's lesson). **Consequence:** suite survives rewording; catches semantic regressions.

## D7. No license (yet)
**Context:** Licensing is an owner's legal decision. **Decision:** documented as an owner action item, not silently chosen. **Consequence:** default copyright applies until decided; reuse requires permission.

## D8. One commit per change, pushed and verified individually
**Context:** Session constraint from the repository owner. **Decision:** every commit pushed alone and verified against origin before the next. **Consequence:** a clean, reviewable history at the cost of some CI red windows when an index lands before its targets (accepted and immediately resolved).
