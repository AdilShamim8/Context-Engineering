# Glossary Quiz — Two-Minute Definitions

> All 60 glossary terms as quiz prompts. Cover the right column (or have someone read the left). Two minutes total: a definition that needs more than one breath counts as a miss — send misses to the flashcard leeches.

| Term (you define) | One-breath answer |
|---|---|
| Context engineering | Designing everything the model sees at inference, and the machinery around it |
| Prompt engineering | The instruction layer inside that whole |
| Component kind | Classification of a context element; policies attach to kinds |
| Trust boundary | Line between app-authored and external content; rendered differently, never merged |
| Evidence | Retrieved grounding content; untrusted by default: delimited, screened, cited |
| Provenance | Machine-readable lineage: source, version, access, retrieval path |
| Citation | Answer-level reference grounded in provenance |
| Access level | Authorization class filtered *before* assembly; prompts are not access control |
| Fail-closed | Missing/unknown authorization refuses rather than passes |
| Authorization pair | Same question, two access levels, two correct answers (one a refusal) |
| Version (of a source) | Iteration identity enabling supersession and conflict resolution |
| Superseded | Replaced by a newer version; audit-only, never answers |
| Freshness policy | Age rules: refuse / flag / allow-stale |
| Stale evidence | Superseded content presented as current; confident, citable, wrong |
| Chunking | Splitting docs into retrievable units: size, overlap, structure-aware |
| Chunk | A retrievable unit carrying source reference and position |
| Inverted index | word→docs mapping behind lexical search |
| BM25 | Lexical ranking with TF saturation and length normalization |
| Embedding | Dense vector for semantic similarity; optional adapter here |
| Hybrid retrieval | Lexical + semantic fused (RRF) |
| RRF | Rank fusion: Σ 1/(k+rank), k≈60; needs no score normalization |
| Reranking | Second-stage refinement of allowed candidates |
| Metadata filtering | Hard pre-ranking constraints for absolute invariants |
| MMR | Relevance balanced against redundancy in selection |
| Selection | Choosing candidates for context: relevance, recency, authority, diversity |
| Budgeting | Dividing the window across components under contention |
| Reserved output | Tokens set aside for the response; missing it = mid-generation cutoffs |
| Truncation | Cutting to fit; a policy decision, marked, never silent |
| Summarization (rolling) | Running note of windowed-out history |
| Extraction | Compression keeping original wording; pinned facts survive |
| Pinned fact | Name/number/ID that survives compression by construction |
| Compression | Any token-reducing transformation; always potentially lossy, always measured |
| Assembly | Ordering, labeling, delimiting, serializing into the request |
| Lost in the Middle | Position effect: mid-context content attends least; measure, don't assume |
| Progressive disclosure | Compact first, expand on demand; fails if the compact form doesn't advertise |
| Prefix cache | Reuse of stable leading content; order stable content first |
| Semantic cache | Meaning-keyed response cache; dangerous without governance keys |
| History | Windowed transcript of the current conversation |
| Memory | Cross-session retention under explicit policies |
| Pinned constraint | Hard rule re-injected every request; survives windowing |
| State | Deterministic application truth; never model-inferred |
| Findings ledger | Structured claim store consulted per agent step, not transcripts |
| Checkpoint | Minimal snapshot for resuming an interrupted step |
| Tool definition / result | Trusted schema / untrusted bounded output |
| Prompt injection | Attacker content executed as instructions — confused deputy |
| Confused deputy | Privileged component tricked by untrusted input; defense lives outside |
| Permission layer | The enforcement that holds even when the model is fooled |
| Canary string | Planted fake-sensitive marker proving redaction works |
| Redaction | Masking sensitive content at the boundary; log the event, not the content |
| Derived representation | Computed stand-in (summary, OCR, caption); inherits trust and provenance |
| Hallucination | Confident output ungrounded in provided context; symptom before defect |
| Golden case | Input + required facts + expected sources + forbidden content |
| Injection adjacency | Benign/adversarial pair; the policy answer must survive both |
| Ablation | Disable one component, measure category-level effect |
| Trace | Per-stage structure record; the debugging raw material |
| Degradation ladder | normal → shed → degrade → fail loud; safety stages never on it |
| Deterministic demonstration | Fully reproducible without a model API |
| Effective working set | High-value fraction of the window actually occupied |
| Context window | Max tokens per request; provider-specific, verify before relying |

**Scoring:** 55+ clean = glossary locked · 40–55 = review the misses' chapters · <40 = the glossary is a reading list, not yet a vocabulary.
