# Scenario Bank — Retrieval and Knowledge

> Ten real-world scenarios in interview form: situation → your move → the follow-up to expect. Practice answering aloud in under two minutes each; the [retrieval cheatsheet](../cheatsheets/retrieval.md) is the reference.

1. **"Answers cite a policy that changed last month."** Move: verify assembled request shows which version; check index rebuild trigger and version-selection key; fix as a current-version filter; pin with a version-pair golden case. Follow-up: "Why not tell the model to prefer recent docs?" — Instructions are preferences; invariants belong in filters.

2. **"Retrieval finds the right document but the wrong section."** Move: boundary diagnosis — is the answer sentence split at a seam? Structure-aware chunking or neighbor-chunk assembly; verify with the failing query. Follow-up: "What does overlap actually buy you here?" — seam survival, at duplication cost.

3. **"Users search 'PTO' but the corpus says 'vacation.'"** Move: cheapest query-side fix first (alias rewrite), measure; escalate to embeddings only if paraphrase misses dominate the measured miss set. Follow-up: "Why not embeddings immediately?" — infra cost, exact-term regression risk, and lexical+filters may already be enough.

4. **"The corpus has 30k docs; everyone says we need a vector DB."** Move: decision procedure — measure the lexical miss set on real queries; if misses are paraphrase-shaped, pilot embeddings behind the provider interface; if exact-term shaped, fix the corpus vocabulary instead. Follow-up: "What's the maintenance cost you're weighing?" — two indexes, sync, freshness triggers, cost.

5. **"Finance docs keep answering HR questions."** Move: metadata filtering discipline — type/department filters pre-ranking; if metadata is wrong, fix the manifest (governance defect, not a ranking defect). Follow-up: "When is reranking the right fix?" — preference among allowed candidates, never a hard invariant.

6. **"Our top-k=5 sometimes misses the answer at rank 6."** Move: diagnose before tuning — is it a recall problem (raise k, better first-stage) or a ranking problem (rerank)? The miss set tells you which. Follow-up: "What does raising k cost?" — noise, budget, distractor risk.

7. **"Two documents contradict; the model picks the wrong one."** Move: is one superseded (version selection) or are both current (authority ordering, then surface the conflict in the answer)? Contradiction inside one corpus is a governance bug to file. Follow-up: "What if both are current and authoritative?" — the system must not silently choose; say so and cite both.

8. **"Search works in the demo environment, fails in production."** Move: environment diff — same index? same corpus version? same filters (tenant/prod flags)? Traces from both, compare stage by stage. Follow-up: "How would you have caught this pre-deploy?" — golden suite runs against the prod-built index in CI.

9. **"Latency budget can't afford reranking anymore."** Move: degradation rung — shed rerank under load, keep it for hard queries if measurable; never shed access filtering or screening. Follow-up: "How do you know quality didn't collapse?" — category-level golden suite on the degraded path.

10. **"The business wants 'search everything we have, let the model sort it out.'"** Move: the big-window trap (cost, dilution, distractors, no access control) + the governed-corpus argument; propose measured retrieval with a quality bar. Follow-up: "Convince the CFO in one sentence." — "Retrieval answers from the right 1% of documents at 1% of the cost, with citations you can audit."

**Drill:** pick three, answer aloud, then write your own eleventh scenario from your work — interviewers can tell borrowed stories from lived ones.
