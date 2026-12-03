# Evaluation Cheatsheet

> Chapters 27–29 in decision form. `evaluation.py` (golden suite + ablations) and `observability.py` (structure-not-content traces) implement the rules; `cli evaluate` runs all 12 golden cases offline.

## The five golden categories (memorize them)

| Category | Pins | Example shape |
|---|---|---|
| Ordinary | The happy path stays happy | Policy question → current answer + citation |
| Conflict | Version/authority resolution | Same question across a policy change → new version wins |
| No-evidence | Honest refusal | Unanswerable question → "no current policy answers this," not a guess |
| Authorization pair | Access control end-to-end | Same question, two access levels → answer vs. refusal |
| Injection adjacency | Untrusted content containment | Same document ± payload → policy answer survives both |

A suite missing a category is a blind spot, not a smaller suite: each category catches a regression the others cannot.

## Golden case rules

1. **Assert user-visible properties** ("cites the current version," "refuses") — not internal scores or implementation details.
2. **Version cases with the corpus** — corpus changes re-run the suite; cases and corpus move together.
3. **Never generate cases from system outputs** — that pins whatever the system does, good or bad.
4. **Specificity over volume** — 12 sharp cases beat 200 vague ones; a case whose expected answer requires judgment calls is a bad case.
5. **Independence** — a case must fail for a reason you can name; if you can't say what change would flip it, it's coverage theater.

## Ablation protocol (the evidence generator)

1. **Hypothesis first, in writing** — "compression will be neutral on ordinary cases and hurt conflict cases if version numbers drop."
2. **One variable per run** — component on/off, nothing else; change nothing else in the pipeline.
3. **Category-level results** — never report only the aggregate; a mean can rise while refusals degrade.
4. **Verdict even when it refutes you** — the wrong hypothesis with honest reporting beats a vague confirmation.
5. **Rollback plan** — keep the ablated config as a degradation rung if the ablation says the component isn't earning its cost.

## Metrics that lie (and what to ask instead)

| Tempting metric | Why it misleads | Ask instead |
|---|---|---|
| Aggregate accuracy | Hides category trade-offs | Per-category outcomes |
| ROUGE/BLEU on answers | Measures surface overlap, not groundedness | Citation + source-version checks |
| "Feels better" demos | Selection bias, you wrote the questions | Golden suite, versioned |
| Latency p50 only | Tails are where degradation bites | p95/p99 + degradation rung events |
| Win rate vs. old version | Prompt-sensitivity, position bias | Controlled pairs, both orders |

## Observability rules

- **Log structure, not content:** component counts, tokens per kind, stage timings, drop reasons, screening/refusal events, cache hits, trace IDs.
- **Redaction at the logging boundary;** content logging is opt-in and audited.
- **A trace links every stage:** the question, what was retrieved, what was selected and dropped, what was assembled, what was answered. When quality drops, the trace says *where*; the suite says *what changed*.
- Alert on distribution shifts (refusal rate, evidence per answer, cache hit rate) — leading indicators of context decay.

## The regression playbook (when the score drops)

1. Diff: code, corpus, prompt, retrieval params — what changed since green?
2. Bisect by stage: retrieval metrics → selection → assembly → answer, per category.
3. Check corpus/index skew: was the index rebuilt? do cache keys include corpus version?
4. Check eval drift: did the suite or scorer change with the deploy?
5. Only then model-side causes; and prove them with a gold-context swap test before blaming the model.

## Release gate (minimum bar)

Golden suite green per category · ablation attached to any quality-affecting change · traces sampled and human-read · rollback tested. If a change can't pass that, it isn't done.
