# Retrieval Cheatsheet

> Chapters 5–9 in decision form. `chunking.py`, `retrieval.py` (BM25 + RRF), and `provenance.py` implement the rules; Lab 07 makes the parameter effects predictable.

## Corpus governance (before any retrieval works)

| Field | Why it exists | Failure without it |
|---|---|---|
| Source + owner | Accountability, authority ranking | Can't weigh conflicting answers |
| Version + effective date | Current-version selection | Stale answers |
| Access class | Pre-assembly filtering (fail-closed) | Restricted content in unauthorized context |
| Freshness posture | Staleness gates (refuse/flag/allow) | Confident, expired answers |
| Sensitivity | Compression/redaction policy | Summaries of must-not-summarize docs |

Rule zero: **retrieval can only be as trustworthy as the corpus** — no ranking function fixes an ungoverned index.

## Chunking decisions

- **Boundaries first:** split on structure (headings → sections → paragraphs) before any fixed size. Semantic units surviving beats size tuning.
- **Size:** start ~1–2 paragraphs for policy/QA; smaller only when a measured query set shows precision problems; larger when chunks fragment single-idea documents.
- **Overlap:** 10–20% to survive boundary cuts; more buys little and duplicates retrieval results.
- **Never chunk past an access boundary:** a chunk spanning two access classes inherits the *stricter* one — or the split is wrong.
- **Each chunk carries provenance:** source, version, section path, ordinal. Citations and conflict resolution depend on it.

## Lexical vs. semantic vs. hybrid

| | Choose when | Fails when |
|---|---|---|
| BM25 / lexical | Exact terms, IDs, code, rare words; no infra budget | Synonyms, paraphrase, vocabulary mismatch |
| Embeddings | Paraphrase-heavy queries, fuzzy intent | Exact strings, negation, out-of-domain terms, rare tokens |
| Hybrid (RRF fusion) | Default production posture — union of strengths | You must maintain two indexes + a fusion weight |

Adoption order: **lexical + metadata filters first**; add semantic when a measured miss set shows paraphrase losses (Ch. 7–8). The `EmbeddingProvider` interface exists for exactly this upgrade.

## Filters vs. reranking — the invariant line

- **Hard invariants** (tenant, access, status=current, date): **filters, pre-ranking**. No score threshold may guard an absolute rule.
- **Soft preferences** (relevance among allowed candidates): **rank/rerank** freely.
- Interview one-liner: *filters decide what may be seen; ranking decides what's most useful.*

## Query-side moves (in escalating order)

1. **Rewrite** (normalize, expand acronyms) — cheap, deterministic.
2. **Decompose** multi-part questions — retrieve per part, merge with provenance.
3. **Rerank** top-k with a stronger scorer — only if measured to earn its latency.
4. **Iterate** (retrieve → read → retrieve again) — agent territory (Ch. 21); cost grows per hop.

Each stage must justify itself on a golden query set; "more stages" is not a quality strategy (Ch. 8).

## Freshness and version selection

- Selection key: `effective_date <= now AND status = current`; superseded versions are audit-only.
- Stale-posture documents (allow/flag/refuse) drive answer behavior, not just ranking.
- **Rebuild triggers:** every corpus mutation must invalidate/rebuild the index and any answer caches keyed on corpus version. The #1 stale-answer bug is a missing trigger (Ch. 9, 16).

## Number-drill (predict before running — Lab 07)

- Doubling chunk size ≈ halves chunk count, raises per-chunk noise; recall of *fragmented* facts can improve while precision drops — which way depends on your corpus. Write the prediction, then run the lab; the reconciliation is the learning.
- RRF fusion is robust to each ranker's absolute scores — it uses ranks only. That's why it's the default fusion here.
- Top-k: raise k when recall on the miss set is the problem; lower k when distractors pollute. Diagnose first, tune second.
