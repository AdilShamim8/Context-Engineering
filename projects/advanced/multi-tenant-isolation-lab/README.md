# Project — Multi-Tenant Isolation Lab (Advanced)

> Tier: Advanced · Prerequisites: Parts II, VI, VIII (Chapters 9, 24–26, 30)
> Builds on: `provenance.py` (access policies), `security.py`, `corpus.py` (manifest) · Tests to extend: `test_provenance.py`, `test_security_pipeline.py`

## Objective

Prove, with tests an auditor would accept, that a corpus serving multiple tenants *cannot* leak: that tenant A's questions can never be answered from tenant B's documents, that caches cannot cross tenants, and that the failure modes — mislabeled access, unknown access levels, manifest drift — fail closed. This is Part VI's layered defense applied to the hardest production constraint: isolation you must demonstrate, not assert.

The lab builds a two-tenant corpus (extend Nimbus: Dynamics and a fictional second company, Cirrus Logistics), then attacks its own boundaries.

## The system to build

1. **Two-tenant corpus.** Partition the synthetic corpus by tenant in the manifest (`tenant: nimbus | cirrus`), with at least: one document per tenant that answers the *same question differently* ("How many remote days per week?"), one cross-referencing document (a joint vendor policy both tenants can see), and one deliberately mislabeled document (tenant field wrong) to be caught by validation.
2. **Tenant-aware request path.** Retrieval predicates filter `tenant` *and* `access` before ranking; assembly labels evidence by tenant; the responder cites with tenant + source. The same question to the two tenants must produce two different, correct, cited answers — that pair is your golden pair.
3. **The cache attack.** Implement the answer cache correctly (key includes tenant + access + corpus version), then implement it *naively* (question only) behind a flag. Write the test that shows the naive cache serving tenant A tenant B's answer — the demonstration that "caches inherit access" is a security property, not a performance note.
4. **The failure drills.** For each: unknown access level, missing tenant in a request, manifest entry with tenant but no access, retrieval predicate that throws mid-filter — assert fail-closed (refusal or error, never best-effort data). One drill must also verify the *trace* shows the refusal reason: auditability of the boundary is part of the boundary.
5. **The isolation report.** A matrix: attack/drill × mechanism (filter, cache key, fail-closed, trace) × result, with the test name pinning each cell.

## Deliverables

1. The partitioned corpus + manifest (with the planted mislabel and its validator error).
2. The tenant golden pairs (same question, two tenants, two cited answers).
3. The naive-cache demonstration test (leak shown, then fixed by the governance key).
4. The failure-drill suite and the isolation matrix.

## Definition of success

An auditor reading only your matrix and test names can verify every isolation claim without trusting prose — and you have written one paragraph on what this lab *cannot* prove (e.g., embedding-level leakage if a semantic ranker is added later: cross-tenant similarity can surface content through ranks — name the future mitigation). Naming the boundary's edge is the senior move.
