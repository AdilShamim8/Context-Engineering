# Exercise Bank — Parts I–III

> Extra practice problems beyond each chapter's Exercises section, with difficulty tags. Answers are deliberately not given here: each problem resolves to a repo artifact (run it, read it, reconcile). Where a problem needs code, the library already provides the parts.

## Part I — Foundations

1. **[E]** The nine component kinds: take this morning's last email thread and classify every sentence you would forward to an assistant into kinds. Which kinds dominate real work?
2. **[E]** Estimate this file's token count (`glossary/glossary.md`) three ways: gut feel, chars/4, the library estimator. Order the three estimates by error against the estimator.
3. **[M]** Build a bundle where the *instructions* alone exceed a 500-token budget. What should `allocate` do? Verify your prediction, then write the one-line rule this failure teaches.
4. **[M]** Write a swap test for "is this a retrieval or a model failure?" on the question "What is the quarterly wellness stipend?" — replace retrieved evidence with the gold sentence by hand and run the responder.
5. **[H]** Diagnose without running: given `demo_bundle.json`, predict the exact set of components dropped at `--total 1500`, then verify with `budget`. Score yourself per component.

## Part II — Knowledge and retrieval

6. **[E]** Add a fictional synonym problem to the corpus: create a two-sentence doc that calls vacation "annual leave." Show a query where the alias table must grow.
7. **[E]** Retrieve with "What do I do if the error rate rises during a rollout?" and mark, for each top-5 chunk, whether its *heading* alone would have answered. What does that say about chunk metadata?
8. **[M]** Construct a question whose answer sits across a chunk seam at `max_words=60` but not at the default. (Lab 07's Experiment 2 formalizes this — your job is to *find* the seam first by reading chunk texts.)
9. **[M]** The corpus has two restricted documents. Write the retrieval predicate that fails closed for a caller with access `["public"]` and verify both documents are unreachable — by predicate, not by ranking.
10. **[H]** Design (on paper) the minimal change to make `LexicalIndex` tenant-aware: what changes in the index, in the predicate, in the trace? (The multi-tenant isolation lab project builds exactly this.)

## Part III — Construction

11. **[E]** Run `inspect --mark-spans` and find the component with the *middle* span. Why is it there, and what would move it first?
12. **[M]** Force the allocator into its truncate-vs-drop decision on a component of your choice: engineer the bundle and budget so the decision fires, and record which branch it took and why.
13. **[M]** Take the 600-token policy from Lab 13 and compress to 150 tokens with `extractive_compress`. Which of the five pinned facts survived? Which didn't, and would *you* have kept them?
14. **[H]** Implement (30 lines) a naive question-only answer cache over `ask`, then write the test that demonstrates the leak the governance key prevents. (This is the multi-tenant lab's cache attack, in miniature.)
15. **[H]** Your history grows 800 tokens/turn; evidence needs 6K; window is 32K; output 2K. Compute the collapse turn, then design two policies with different loss profiles and state when each is right.

**Difficulty:** E = beginner, M = intermediate, H = advanced. A part is "worked" when its H problems no longer require the solutions' hints — which live in the chapters they cite.
