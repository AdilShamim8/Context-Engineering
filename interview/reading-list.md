# Reading List — The Guided Path

> The [references](../references/references.md) file is the scholarly record; this list is the *reading order* for a learner, with why-now annotations. All entries are real, published sources cited in the references file with review dates.

## Before Part I (orient, ~30 min)

1. **Anthropic — *Effective context engineering for AI agents*** — the framing piece: context as a scarce resource, compaction, just-in-time retrieval. Read first so the curriculum's vocabulary lands on something.
2. **Microsoft — *AI Agents for Beginners*, Module 12** — the beginner cross-check: confirm the definitions you just acquired match a second source.

## With Part I (foundations, ~45 min)

3. **Liu et al. — *Lost in the Middle*** — read before Chapter 13 needs it: position effects are real, variable, and measurable. Note the paper's own caveats; the curriculum teaches the measure-it-yourself protocol for exactly that reason.

## With Part II (retrieval, ~90 min)

4. **Robertson & Zaragoza — *The Probabilistic Relevance Framework: BM25 and Beyond*** — read the BM25 chapter only; you implemented it, now meet its reasons (saturation, length normalization).
5. **Cormack et al. — *Reciprocal Rank Fusion Outperforms Condorcet…*** — short, and it justifies the fusion default you ran in Lab 07.
6. **Karpukhin et al. — *Dense Passage Retrieval*** — the dense-retrieval contrast case: what embeddings change and what they don't.
7. **Lewis et al. — *RAG* (2020)** + **Gao et al. — *RAG Survey* (2023)** — the origin and the map; the survey's Naive→Advanced→Modular ladder mirrors Chapter 7's escalation.

## With Part V (agents, ~40 min)

8. **Yao et al. — *ReAct*** — the interleave-reason-act loop the orchestrator simplifies.
9. **OpenAI — *Harness engineering*** — the environment perspective: what the system supplies so the agent doesn't have to remember.
10. **Shinn et al. — *Reflexion*** — self-verification and notes as agent context.

## With Part VI (security, ~40 min)

11. **OWASP — Top 10 for LLM Applications** — the risk categories behind Chapter 24's defense table; versioned, so check the current list.
12. **OWASP — GenAI Security Project** — broader framing for the governance chapter.

## With Part VIII (production, optional)

13. **Asai et al. — *Self-RAG*** — adaptive retrieval as a production pattern (retrieve only when confidence demands it).

## How to read papers in this field

- **Claims are dated.** Anything about a specific model's behavior gets re-verified against the model you actually run; the references file's review dates are the honesty marker.
- **Mechanisms over results.** You are reading for the *mechanism* you can implement and test (you implemented BM25 and RRF; that's worth more than any benchmark table).
- **One paper, one artifact.** After each paper, name the one thing you'd build to verify its claim on your own corpus — that habit is the difference between reading and research.
