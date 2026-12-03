# Cost Optimization Cheatsheet

> Chapter 31 in decision form: the order of operations for cutting token cost without cutting quality. Every step is measured; "cheaper" that skips the golden suite is not cheaper.

## The order (never skip ahead)

1. **Measure per-stage, per-kind.** Traces + budget reports give the actual distribution; the biggest line item is usually not the suspected one.
2. **Order stable content first.** System prompt, tool definitions ahead of volatile evidence → unlocks provider prefix caching with zero quality risk. The cheapest win in most systems.
3. **Compress the volatile.** History → rolling summaries with pinned facts; evidence → extractive selection; never compress what must be quoted.
4. **Shrink tool definitions.** Remove unused parameters and redundant descriptions — definitions are per-request fixed cost.
5. **Progressive disclosure instead of full documents.** Titles/summaries + expand-on-demand converts fixed cost to per-use.
6. **Cache answers with governance keys.** question + corpus version + access class + policy version; a wrong cache hit costs more than the tokens saved.
7. **Model tiering last.** Route easy requests to cheaper models — only after structure is optimal, and gated per category on the golden suite.

## What each step risks (and the guard)

| Step | Risk | Guard |
|---|---|---|
| Reordering | Position effects | A/B on golden suite categories |
| Compression | Lost facts | Pinned-fact survival checks |
| Tool shrink | Model misuse | Tool-use golden cases |
| Caching | Stale/leaked answers | Governance keys + TTL |
| Tiering | Quality cliff on hard cases | Category-level routing eval |

## The one-line diagnostic

If you cannot say where last month's tokens went (per kind, per stage), cost optimization has not started — it's guessing with a dashboard.
