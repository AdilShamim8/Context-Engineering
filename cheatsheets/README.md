# Cheatsheets

> Single-page quick references for the moments you need the answer *now*: during a build, a review, a debug session, or the final hour before an interview. Each sheet compresses a curriculum part into decisions and numbers; chapters remain the source of truth.

| Sheet | Covers | Curriculum |
|---|---|---|
| [Token and budget cheatsheet](token-budget.md) | Estimation, budgeting rules, degradation order | Ch. 2, 12 |
| [Retrieval cheatsheet](retrieval.md) | Chunking, BM25 vs. embeddings, filters vs. rerank, freshness | Ch. 5–9 |
| [Security cheatsheet](security.md) | Injection layers, trust rules, redaction, fail-closed | Ch. 24–26 |
| [Evaluation cheatsheet](evaluation.md) | Golden categories, ablation, traces, metrics that lie | Ch. 27–29 |
| [Assembly and ordering cheatsheet](assembly-ordering.md) | Position rules, strategy table, labeling | Ch. 3, 13 |
| [Memory and agents cheatsheet](memory-agents.md) | Windowing, memory policies, per-step assembly, tool rules | Ch. 17–22 |
| [Pipeline and reliability cheatsheet](pipeline-reliability.md) | Stage defect homes, degradation ladder, failure rules | Ch. 10, 30 |
| [Multimodal cheatsheet](multimodal.md) | Per-modality budgets, proxies, channel injection | Ch. 23 |
| [Governance cheatsheet](governance.md) | Governed artifacts, change management, audit posture | Ch. 26 |
| [Debugging cheatsheet](debugging.md) | Wrong-answer → fixed-stage procedure | Ch. 4, 29 |
| [Cost optimization cheatsheet](cost-optimization.md) | The token-cost order of operations, with guards | Ch. 31 |
| [Metrics that matter](metrics-that-matter.md) | Honest measurement: blind spots and guard pairs | Ch. 27–29 |

## Standing conventions

- Every sheet's rules are stated as *decisions* ("do X when Y"), not facts — cheatsheets exist to choose, not to teach.
- Where a rule is model- or provider-dependent, the sheet says "verify" and names the verification, in keeping with the repository's dated-claims policy (`ROADMAP.md`).
- Print them, fold them, or keep them open in a split — but re-generate the habit of citing the chapter when a teammate asks "why?"
