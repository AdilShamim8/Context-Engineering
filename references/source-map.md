# Source-to-Artifact Matrix

> Every technical source the upgrade drew on, mapped to repository coverage, the gap it revealed, the original implementation, its lab/test, and its access status. Review dates are the honesty marker: re-verify provider-specific claims before relying on them.

| Source (URL) | Concept | Coverage before | Gap | Implementation / lesson | Lab & test | Reviewed | Access |
|---|---|---|---|---|---|---|---|
| [Anthropic — Effective context engineering for agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | Context as scarce resource; compaction; just-in-time retrieval | Ch. 1–16 (original build) | Failure modes not executable | `failures.py` — twelve modes as fixtures | Lab: failure laboratory; `test_failures.py` | 2026-12-17 | Public page |
| [Liu et al. — Lost in the Middle](https://arxiv.org/abs/2307.03172) | Position effects | Ch. 13 (concept + lab 13) | Fixtures for the failure mode | `failures.py::failure_position_dependent_loss` | Failure lab, mode 4 | 2026-12-17 | Public paper |
| [Lewis et al. — RAG](https://arxiv.org/abs/2005.11401) | Evidence-grounded generation | Ch. 7 baseline | — (covered) | `retrieval.py` + assistant | gc-01…gc-14 | 2026-12-17 | Public paper |
| [Gao et al. — RAG Survey](https://arxiv.org/abs/2312.10997) | Naive→Advanced→Modular RAG ladder | Ch. 7–8 | Dense side missing | `embeddings.py` (provider boundary + synthetic fixtures) | `test_embeddings.py` | 2026-12-17 | Public paper |
| [Karpukhin et al. — DPR](https://arxiv.org/abs/2004.04906) | Dense retrieval; passage encoders | Ch. 7 (concept only) | No dense implementation | `DenseRetriever` + `CosineIndex` | `test_embeddings.py` | 2026-12-17 | Public paper |
| [Cormack et al. — RRF](https://dl.acm.org/doi/10.1145/1571941.1572114) | Rank fusion | `retrieval.py::rrf_fuse` (original) | No hybrid benchmark | `hybrid_search` + metrics lab | `lab-retrieval-metrics` | 2026-12-17 | Public paper |
| [DSPy](https://dspy.ai/) · [GitHub](https://github.com/stanfordnlp/dspy) | Programs over prompts | None | Entire track | `adapters/dspy_track.py` (guarded, offline-first) | `test_dspy_track.py` | 2026-12-17 | Public docs |
| [GEPA](https://arxiv.org/abs/2507.19457) | Reflection-based optimization | None | Optimizer discipline | `optimize()` with leakage refusal + budget protocol | `test_dspy_track.py` (split discipline) | 2026-12-17 | Public paper |
| [Agent Skills spec](https://agentskills.io/specification) | SKILL.md, progressive disclosure | Ch. 15 (concept) | No implementation | `skills.py` registry + 6 example skills | `test_skills.py` (security incl.) | 2026-12-17 | Public spec |
| [MCP spec](https://modelcontextprotocol.io/specification/latest) | Tool/resource protocol boundary | Ch. 20 (tools, concept) | Boundary comparison taught only | `qa-agent-skills.md` taxonomy (skills/tools/MCP/subagents) | — (conceptual) | 2026-12-17 | Public spec |
| [Elastic — Hybrid search](https://www.elastic.co/docs/solutions/search/hybrid) | Lexical+dense blending practice | RRF only | No dense side to blend | `hybrid_search` over real retriever objects | `lab-retrieval-metrics` | 2026-12-17 | Public docs |
| [OWASP LLM Top 10](https://owasp.org/www-project-top-10-for-large-language-model-applications/) | Injection, agency, disclosure | Ch. 24–26 (original) | Attack corpus scattered | `attack-corpus.md` consolidated fixtures + failure lab mode 9 | `test_skills.py` security; Lab 24 | 2026-12-17 | Public |
| Knize — *Scaling Search and Retrieval* (O'Reilly TOC) | Sharding, ANN/HNSW, freshness, access-aware retrieval | None (no scaling) | Scaling absent | `sharded.py` simulator (df-drift lesson, visible failure) | `test_sharded.py`, `lab-sharded-retrieval` | 2026-12-17 | **TOC-level only** (no full access) |
| Taylor — *Context Engineering with DSPy* (O'Reilly TOC) | Failure diagnosis; optimizers | DSPy absent | Entire track | `dspy_track.py` + advanced chapter (independent implementation) | `test_dspy_track.py` | 2026-12-17 | **TOC-level only** |
| Huyen — *AI Engineering* (O'Reilly, ch. 3–6/8/10 TOC + public repo) | Evaluation methodology, dataset engineering, monitoring | Ch. 27–29 (original) | Component metrics absent | `metrics.py` (P@K, R@K, MRR, nDCG, context metrics) | `test_metrics.py` | 2026-12-17 | **TOC + public repo** ([aie-book](https://github.com/chiphuyen/aie-book)) |
| Soares — *Agent Skills* (O'Reilly TOC) | Skill architecture, lifecycle | Skills absent | Registry + security | `skills.py` + example skills | `test_skills.py` | 2026-12-17 | **TOC-level only** |

## Access statement

The four O'Reilly books were used **at table-of-contents/public-description level only**. No paywall was bypassed, no book content downloaded or redistributed, no chapters, diagrams, examples, or exercises copied. All implementations in this upgrade are original; the books' public topic lists oriented the gap analysis (which is exactly what a TOC is for). Huyen's public companion repository is open on GitHub and cited where used.
