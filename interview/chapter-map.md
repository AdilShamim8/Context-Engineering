# Chapter → Interview Question Map

> Which chapter answers which interview question. Use it two ways: after studying a part, answer its mapped questions cold; before an interview, take your three weakest questions and read the chapters they point to. Question numbering follows the [Q&A bank](qa-bank.md) (Q1–Q42) and the [question pool](question-pool.md) (P1–P60).

## Part 0 — Orientation (Ch. 0.1–0.3)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 0.1 Introduction | — (context) | What this discipline is and why it exists beyond prompt writing |
| 0.2 Prerequisites | Self-check only | Whether you're ready for Part I; gaps to fill first |
| 0.3 Environment + first experiment | Q1 support | The thesis demonstrated: same question, three contexts, three answers — including confident-and-stale |

## Part I — Foundations (Ch. 1–4)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 1 Fundamentals | Q1, P1, P8 | The definition, the component taxonomy, adjacent disciplines, the lifecycle |
| 2 Tokens and windows | Q2, Q5, P2, P3, P8 | Estimation and its limits; why big windows don't solve context |
| 3 Anatomy of context | Q3, P7 | The nine component kinds and the policies that attach to them |
| 4 Quality and diagnosis | Q4, Q6, P4, P5, P6 | The diagnostic procedure; failure taxonomy; swap tests |

## Part II — Knowledge and retrieval (Ch. 5–9)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 5 Corpus design | Q7, P9 | Governance fields and the failure each prevents |
| 6 Ingestion | P9 support | Structure preservation, provenance from the first mile |
| 7 Chunking + retrieval | Q8, Q9, P10–P13 | Size/boundary/overlap trade-offs; lexical vs. semantic |
| 8 Advanced retrieval | Q9, P14, P18 | Query transforms, reranking, fusion — and when each earns its cost |
| 9 Provenance/freshness/access | Q10, Q12, P15–P17 | Version selection, fail-closed access, the stale-answer checklist |

## Part III — Construction (Ch. 10–16)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 10 Lifecycle | Q18, P28 | The stages and where defects actually live |
| 11 Selection | P15 support | Composite ranking, dedup, diversity |
| 12 Budgeting | Q13, P19, P20 | Allocator properties; reserves vs. proportional |
| 13 Ordering | Q14, P8 | Position effects and the ordering rules they drive |
| 14 Compression | Q15, P21–P24 | Truncate/summarize/extract; pinned facts; measure always |
| 15 Progressive disclosure | Q16, P25 | Pay-per-use context and its representation failure |
| 16 Caching | Q17, P26, P27 | Prefix vs. semantic; governance-aware keys |

## Part IV — Memory and state (Ch. 17–19)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 17 History | Q20, P30, P31 | Windowing, pinning, corrections as state machines |
| 18 Memory | Q19, Q22, P29, P32, P33 | Classes, policies, conflicts, TTLs, audit |
| 19 State | Q21, P29 | Deterministic app truth, never model-inferred |

## Part V — Tools and agents (Ch. 20–23)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 20 Tool context | Q23, P37, P38 | Definitions vs. instructions; bounding outputs |
| 21 Multi-step workflows | Q25, P39, P40 | Per-step assembly, ledgers, checkpoints, drift |
| 22 Multi-agent | Q26, P41 | Isolation as least privilege; handoff contracts |
| 23 Multimodal | Q27, P43, P44 | Per-modality budgets; new injection channels |

## Part VI — Security (Ch. 24–26)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 24 Prompt injection | Q28, Q29, P45, P46 | Confused deputy; the defense ordering law |
| 25 Privacy | Q30, P50, P51 | Redaction boundaries; canaries; deletion cascades |
| 26 Governance | Q31, P48 | Prompts as config; versioning; audit |

## Part VII — Evaluation and observability (Ch. 27–29)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 27 Evaluation | Q32, Q33, P52–P54 | Golden categories; good assertions |
| 28 Test-driven practice | Q34, P55 | Ablations with hypotheses |
| 29 Observability | Q35, Q36, P57 | Structure-not-content; the regression playbook |

## Part VIII — Production (Ch. 30–33)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 30 Reliability | Q37, P58 | The degradation ladder and its asymmetry |
| 31 Performance | Q39, P59 support | Cost optimization order |
| 32 Deployment | P59 support | Versioned rollouts, regression detection |
| 33 Comparisons | Q40, P59 | RAG vs. long context vs. fine-tuning |

## Part IX — Capstone (Ch. 34–39)

| Chapter | Interview coverage | What you should be able to say after it |
|---|---|---|
| 34 Reference implementation | Q41 | The architecture in 90 seconds, from artifacts |
| 35 Knowledge assistant | Q41 support | The request path, end to end, with the trace to prove it |
| 36–38 Extensions + evaluation project | Q42 | What to build next, with a measurement plan |
| 39 Final capstone | Behavioral (defense) | "Show me" — every claim resolves to an artifact |

## Usage patterns

- **Studying a part:** cover the part, answer its rows cold, then check against the bank. Unresolved gaps → re-work the chapter's lab/exercises (don't re-read).
- **Pre-interview triage:** three weakest questions → this map → the chapters → 40 minutes of re-work each. Cheaper and sharper than a full pass.
- **Interviewers:** this map doubles as a question bank index — pick a row and ask the "what you should be able to say" column as the prompt.
