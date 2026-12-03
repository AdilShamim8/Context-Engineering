# Assembly and Ordering Cheatsheet

> Chapter 13 (ordering) and the assembly half of Chapter 3 in decision form. `assembly.py` implements the strategies; Lab 13 makes the position effects mechanical.

## The ordering decisions, ranked by leverage

1. **Stable + critical first.** Instructions and pinned state open the request; everything else follows in a stable order (stability itself is a feature — it enables prefix caching).
2. **Decisive evidence adjacent to the question.** The evidence that will decide the answer sits closest to the question, not buried mid-context.
3. **Untrusted content in the middle, delimited.** Peripheral and untrusted material goes between the strong positions, wrapped with explicit content-not-instructions labels.
4. **Repeat hard constraints at the end** when the request is long — primacy and recency are the two reliable positions; use both for what must not be lost.

## Strategy selection (from `OrderingStrategy`)

| Strategy | Use when | Cost |
|---|---|---|
| `STABLE` | Deterministic tests; prefix-cache-friendly | Ignores priority signal |
| `PRIORITY_ORDER` | Mixed-priority bundles under pressure | Reorders on every priority edit |
| `PRIORITY_REVERSED` | Demonstrating what happens without priorities (a teaching strategy) | Never a production default |
| `KIND_GROUPED` | Default assistant shape: instructions → evidence → history → tools | Cross-kind interleaving lost |

## Labeling and delimiting rules

- Every component renders with a kind + trust header (`## [evidence | neutral]`) — the model sees what it is reading, and so does every downstream stage.
- Untrusted content gets explicit delimiters stating its nature; escaping prevents delimiter-breakout (Lab 24, Challenge 3).
- Provenance headers on evidence (source, version, date) make citations derivable from the request itself.

## Position-effect facts (with the honesty clause)

- "Lost in the middle" is real but *magnitude varies by model and task* — the rule is a prior, not a law. Measure with an ablation before spending budget on reordering (Ch. 13's protocol).
- Ordering interacts with caching: stable-first ordering is worth more tokens than a marginal relevance gain from reordering, once prefix caching is in play.

## The one-line diagnostic

If the model ignores a component that is demonstrably in context, check its *position* and *label* before blaming the model — `inspect` prints spans; the answer is usually a buried, unlabeled, or mis-trusted component.
