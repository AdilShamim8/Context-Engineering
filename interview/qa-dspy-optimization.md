# Q&A — DSPy and Program Optimization

> Interview questions on evaluation-driven development with DSPy, per the [advanced track](../docs/advanced-tracks/dspy.md). Same shape as the [Q&A bank](qa-bank.md): definition → mechanism → trade-off → failure mode → how to verify.

### Q-D1. What does DSPy change compared to prompt engineering?

**A.** It moves the unit of work from *text* to *program*. You declare typed signatures (inputs/outputs per stage), compose modules, and **optimize against a metric on a training split** — the framework selects demonstrations or rewrites instructions for you. The trade-off: you need trustworthy evaluation (golden cases + a metric) before optimization can mean anything — garbage metric in, confidently optimized garbage out. Verify: the deterministic baseline in `adapters/dspy_track.py` and the split-discipline tests.

### Q-D2. What is a signature, and why does typing matter?

**A.** A signature is the declared contract of one program stage — e.g. Nimbus QA: `(question, authorized_evidence) → (answer, citation_ids)`. Typing matters because it (1) makes the program boundary explicit and testable, (2) lets optimizers restructure the *inside* of a stage without breaking the system, and (3) forces the citation output to exist — the exact property `citations.py` then validates. Our `SignatureSpec` keeps the signature as *data* so the same contract materializes as a `dspy.Signature` when the package exists.

### Q-D3. Few-shot bootstrapping vs. GEPA-style reflection — when each?

**A.** **Few-shot bootstrapping** is cheap: select good demonstrations from the train split into the prompt. Use it first; it fixes format adherence and grounding style quickly. **GEPA-style reflection** (https://arxiv.org/abs/2507.19457) is more expensive: iterative instruction rewriting driven by metric feedback, worth it when few-shot plateaus and the failure mode is *instructional* (the model misunderstands the task) rather than demonstrational. Both burn tokens on the train loop — budget them explicitly, and never let either touch the test split (`assert_no_leakage` raises for exactly this reason).

### Q-D4. How do you prevent train/test leakage in an optimization loop?

**A.** Structurally, not by convention: deterministic splits (case-id hash, no shuffling), an API that *refuses* overlapping ids, and held-out evaluation only after optimization completes. The subtle failure: paraphrase leakage — a test question reworded appearing in train. Mitigate with dedup by answer+source, not just by question text.

### Q-D5. What does "the optimizer made it worse" teach you?

**A.** Three suspects in order: (1) the metric rewards the wrong thing (check: does it measure the behavior the user cares about, per category?); (2) the train split doesn't represent the test distribution (check split composition); (3) the model was already at ceiling for the format (check the baseline's failure breakdown). Optimization amplifies your metric — make sure it's pointing at quality first. That's why the deterministic baseline runs before any model does.

### Rapid fire

1. Signature vs. prompt template? Contract you can test vs. text you can only eyeball.
2. Metric first or optimizer first? Metric — always; optimizing without one is vibe-driven development.
3. Deterministic baseline's role? The floor and the control group: every model claim compares against it.
4. Where do optimized programs' results live? With provenance — provider, model version, date, budget — or they're anecdotes.
