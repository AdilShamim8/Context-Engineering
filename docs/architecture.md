# Repository Architecture

> The system in one page: how the library, curriculum, and applications fit together, and where every piece lives. For the learning path, see [CURRICULUM.md](../CURRICULUM.md); for the guided tour, [cli-tour.md](cli-tour.md).

## The layers

```text
┌────────────────────────────────────────────────────────────┐
│ Applications        apps/knowledge_assistant.py + cli.py   │
│                    (ask / evaluate / budget / inspect /    │
│                     labs — the capstone request path)      │
├────────────────────────────────────────────────────────────┤
│ Pipeline stages    retrieval → provenance → security →     │
│                    selection → budget → assembly →         │
│                    responder (sim.py) — pipeline.py        │
├────────────────────────────────────────────────────────────┤
│ Component model    context.py (kinds, trust, provenance)   │
│                    tokens.py (estimation)                  │
├────────────────────────────────────────────────────────────┤
│ Stateful stores    history.py · memory.py · orchestrator   │
├────────────────────────────────────────────────────────────┤
│ Evidence & eval    corpus.py · chunking.py · evaluation.py │
│                    observability.py                        │
├────────────────────────────────────────────────────────────┤
│ Data (synthetic)   datasets/synthetic/corpus (manifest-    │
│                    governed) + golden/ (14 cases)          │
└────────────────────────────────────────────────────────────┘
```

## The request path (what `ask` actually does)

1. **Load corpus** — current versions only, manifest-validated, fail-closed on unknown access.
2. **Retrieve** — BM25 over chunks with an access predicate applied *before* ranking.
3. **Screen** — injection patterns and PII checks; findings attach per component.
4. **Select** — composite rank (relevance, recency, authority) with dedup and diversity.
5. **Budget** — priority-ordered allocation with truncation markers and a drop report.
6. **Assemble** — labeled, delimited, ordered (untrusted content wrapped).
7. **Respond** — deterministic responder: cited answer or honest refusal.
8. **Trace** — structure-only records at every stage.

Every stage is independently tested (unit), the path is tested end-to-end (integration + golden suite), and the whole thing runs offline.

## Design rules the code enforces

- **Standard library only** — every mechanism is readable and modifiable; optional integrations live behind interfaces (`EmbeddingProvider`, the responder boundary).
- **Determinism first** — tests and labs never need a network or a model.
- **Structure over content** — traces and logs carry decisions, never payload text.
- **Fail-closed access** — unknown authorization refuses, never passes.
- **Governance in the manifest** — versions, access classes, freshness postures are data, not conventions.

## Where to extend

New evidence source → implement the provider interface, keep the filters. New retrieval algorithm → behind `retrieval.py`'s ranker contract. Real model → behind `sim.py`'s `DeterministicResponder` boundary, then re-validate the golden suite (Chapter 35 documents exactly what changes). New domain → copy the corpus governance pattern (Chapter 39's capstone frame).
