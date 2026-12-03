# Frequently Asked Questions

> The questions that recur in issues, reviews, and study sessions. Conceptual answers live here; step-by-step fixes live in [troubleshooting.md](troubleshooting.md).

## Scope and positioning

**How is this different from a prompt engineering guide?**
Prompt engineering designs the instruction layer. Context engineering designs *everything the model sees*: instructions, history, retrieved evidence, memory, tool definitions, tool results, state — plus selection, budgeting, ordering, compression, trust, and evaluation across all of it. Prompts are one component among nine kinds. Chapter 1 draws the boundary precisely.

**Why is there no LangChain / LlamaIndex / framework X?**
The reference library is deliberately standard-library-only: every mechanism (BM25, budgeting, RRF fusion, memory stores, tracing) is visible and modifiable in ~100-line modules, which is the point of a *learning* environment. Frameworks are production tools that hide exactly the decisions this curriculum teaches you to make. The optional-adapters boundary (`EmbeddingProvider`, the responder interface) shows where real integrations would plug in.

**Why a synthetic corporation ("Nimbus Dynamics") instead of real documents?**
Three reasons: governance can be *designed in* (versions, conflicts, access classes, freshness postures all exist deliberately, as teaching instruments); there are zero licensing/privacy questions; and the corpus evolves across the curriculum as new chapters need new failure modes. Real corpora have accidents; this corpus has intentions.

**Is this an interview-prep repo or a curriculum?**
A curriculum first, with an [interview hub](../interview/README.md) built on top. The hub's answers constantly point back to chapters and code because interviewed knowledge that cannot be demonstrated collapses under the first follow-up.

## Using the repository

**Can I use this without any API keys or paid services?**
Yes — that's the design. All 199 tests, every lab, the CLI, the capstone assistant, and the golden suite run fully offline against the deterministic responder (`sim.py`). Model-dependent exercises exist but are explicitly marked optional.

**Python 3.10 vs 3.12 — which should I use?**
Anything ≥3.10 works; CI tests 3.10–3.13. The code deliberately avoids version-specific syntax so the widest range of learners can run it unmodified.

**Do I read chapters in order?**
Yes, on first pass — parts are dependency-ordered (the curriculum's dependency graph is in `CURRICULUM.md`). After that, the hub's study plans route by weakness: the mock interview tells you which parts to re-work.

**What's the fastest way to "get" what this repo teaches?**
Run the four CLI commands in the README *and predict each output before pressing enter*. The gap between prediction and reality is the entire discipline in miniature.

## Concepts that confuse everyone

**"Isn't a big context window the fix for all this?"**
No — Chapter 2's four-part answer: cost/latency scale with input; attention degrades with buried content ("lost in the middle"); more room admits more distractors; and huge windows let you postpone the selection decisions that produce quality. Budget as if the window were small, then enjoy the headroom.

**"Why not just put retrieval results in the prompt and let the model sort it out?"**
Because "the model sorts it out" is precisely what fails: stale versions win on verbosity, restricted content leaks, distractors out-attend the answer, and no one can audit why last Tuesday's answer was wrong. The engineering (filters, selection, ordering, delimiting, tracing) is what makes outcomes explainable and fixable.

**"Prompt injection — can't a better system prompt fix it?"**
No. The model cannot reliably distinguish data from instructions because they share one channel — that's the confused-deputy problem, not a content-filtering problem. Defense is layered and *outside the model*: prevention (filters, allowlists), containment (permissions, confirmation), detection (screening), and only last, instructions. Chapter 24 ranks these; the security cheatsheet compresses it.

**"Why are caches dangerous in a governed system?"**
A cache hit skips the pipeline that enforces governance. If the key is just the question, a user with a different access class receives the first user's answer. Cache keys must include the governance inputs: corpus version, access class, policy version. Chapter 16 exists for this failure alone.

**"Why does evaluation insist on categories instead of one accuracy number?"**
Aggregates hide trade-offs: a mean can rise while refusals silently degrade. The five golden categories (ordinary, conflict, no-evidence, authorization pairs, injection adjacency) each catch a regression the others cannot — that's why the ablation protocol reports per category.

## Contributing

**Can I add a chapter?**
Chapters are part of the curriculum contract (CURRICULUM.md ↔ disk is CI-enforced); propose additions as issues first so sequencing and prerequisites can be agreed. Cheatsheets, interview content, labs, and references are the friendliest entry points — see `CONTRIBUTING.md`.

**Why does the pre-commit hook block my commit over a "link"?**
Because broken links fail CI for everyone downstream. Run `make links` before committing; it takes under a second and names the exact file and target.

**Why no license yet?**
An owner decision, recorded in `ROADMAP.md` and the audit document — adding a license silently for someone else's repository would be wrong. Until decided, default copyright applies and reuse requires permission.
