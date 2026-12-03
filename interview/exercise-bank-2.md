# Exercise Bank — Parts IV–IX

> Continuation of [exercise-bank-1.md](exercise-bank-1.md). Same rules: resolve to artifacts, not answers.

## Part IV — Memory and state

16. **[E]** Run Lab 17 and mark which of your nine predictions missed. For each miss, name the memory.py decision (not luck) that produced the surprise.
17. **[M]** Modify Lab 17's correction to carry `confidence=0.6` below the original's 1.0. Predict, run, reconcile — and write the policy sentence a production system needs for low-confidence corrections.
18. **[M]** Design the memory TTL table for a support assistant: preference, customer fact, incident note. Fill class / TTL / expiry behavior (silent vs. notify) with one example each.
19. **[H]** Implement two-user memory isolation as a test: user A writes a preference, user B retrieves — assert absence. What does the retrieve signature need that it doesn't have?

## Part V — Tools and agents

20. **[E]** Write the tool definition (name, description, params, failure behavior) for a `lookup_policy` tool, then delete the description and observe: what would the model lose? (You are showing why definitions are context.)
21. **[M]** Bound a tool result: take the 400-token calendar payload from Lab 13 and produce head + counts + tail in ≤80 tokens, with the meeting time preserved. What did your bounding rule cost?
22. **[M]** Write the carry-forward policy for a 5-step research workflow: for each of brief / draft / findings / tool outputs, state crosses-boundary or dies, and why.
23. **[H]** Implement drift detection: step outputs checked against the task brief with a 3-line heuristic (overlap of constraint terms). Run the interrupt drill from Chapter 21's exercises.

## Part VI–VII — Security and evaluation

24. **[E]** Run Lab 24; for every text your screening prediction missed, write the pattern that caught it (or explain its absence honestly).
25. **[M]** Add one paraphrased injection to Lab 24's corpus that screening misses. Show what contains it in the current design, and name the layer that would contain it in a real deployment.
26. **[M]** Take Lab 27's Experiment 2 seriously: rewrite the case so the *right* answer passes and each wrong answer fails for a *different, named* reason. That's a suite with bite.
27. **[H]** Design the canary test for redaction: planted markers in a synthetic ticket, asserted absent from traces and present in a redaction *event* count. (observability.py's rule, made concrete.)

## Part VIII–IX — Production and integration

28. **[M]** Write the degradation ladder for the *evaluation* stage itself: what happens when the suite can't run (corpus skew, env break)? What fails loud, and who gets paged?
29. **[M]** Cost-audit one real `ask --show-trace`: tokens per kind, which component is the largest single cost, and the one structural change (ordering? compression?) that would cut it without touching quality.
30. **[H]** The capstone defense, rehearsed: pick any behavior of the knowledge assistant, and assemble its evidence pack — trace, golden case, ablation, security test — in under two minutes. Time yourself; Chapter 39's rubric grades the artifact-to-question resolution speed, and so should you.

**When you're done with all 30:** the mock interview should feel easy. If it doesn't, its failing rounds name exactly which of these exercises to redo — that feedback loop is the entire study system.
