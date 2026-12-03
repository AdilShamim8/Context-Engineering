# Interview Traps and Twists

> The follow-up questions that flip a correct answer into a failed one. Each trap has the instinct (wrong), the recovery (right), and why interviewers use it.

## Trap 1 — "So you'd always use RAG?"

**Instinct:** "Yes, retrieval keeps knowledge current." **Recovery:** "RAG when knowledge changes, needs citations, or is access-controlled; long-context when the whole corpus is small, stable, and needed simultaneously for synthesis; fine-tuning for behavior and format, never for changing facts. The decision procedure, not a default." **Why it's asked:** loyalty to a tool reads as junior; a decision table reads as senior.

## Trap 2 — "Just put it in the system prompt."

**Instinct:** agreeing (it's the obvious place). **Recovery:** depends what "it" is: constraints the model must apply → yes, pinned and versioned; secrets → never (nothing in context is secret); access rules → never (a prompt is a wish, not a mechanism); facts → no, evidence with provenance. **Why:** this trap filters candidates who know prompts are one layer, not the layer.

## Trap 3 — "Your evaluation suite is 100% green — great sign?"

**Instinct:** "Yes." **Recovery:** "Green only means the suite passes; the question is whether the suite bites. If cases were generated from system outputs, green is circular. I check category coverage (all five), assertion sharpness, and whether the suite has ever failed for a reason I could name." **Why:** over-trusting a metric is the failure mode evaluation exists to catch.

## Trap 4 — "Wouldn't fine-tuning fix this?"

**Instinct:** accepting the frame (model-side fix). **Recovery:** reframe by layer — is the failure missing evidence (retrieval), wrong version (provenance), buried fact (ordering), or truly model capability? Prove the layer with a swap test before touching weights; fine-tuning is the most expensive, slowest-to-iterate, hardest-to-audit fix, and it can't fix stale knowledge at all. **Why:** "retrain/prompt harder" as a reflex is the anti-pattern this whole field exists to move past.

## Trap 5 — "What's the best chunk size?"

**Instinct:** a number. **Recovery:** "Structure-aware boundaries first; size tuned on a measured query set. Small chunks buy precision at fragmentation risk; large buy coherence at noise cost. The honest answer starts 'it depends on the corpus and queries — here's the procedure,' because anyone quoting a magic number hasn't measured their own system." **Why:** magic numbers expose unmeasured practice.

## Trap 6 — "We don't need access control — users are internal."

**Instinct:** agreeing politely. **Recovery:** internal ≠ uniform: salary bands, incident reports, legal docs all coexist with general staff. The failure isn't malice, it's retrieval surfacing restricted content into an unauthorized answer. Access classes are cheap at ingestion and impossible to retrofit at the model. **Why:** security instinct under social pressure.

## Trap 7 — "The model got it wrong — fix the prompt."

**Instinct:** prompt editing. **Recovery:** capture the assembled request first; find the layer (the four-way split: prompt/context/model/application); fix at that layer; pin with a test. "Fix the prompt" without diagnosis is how systems accumulate 4,000-token instruction essays that still fail. **Why:** diagnosis-before-patch is the entire discipline in miniature.

## Trap 8 — "Caching is just an optimization, right?"

**Instinct:** "Yes, a perf detail." **Recovery:** "Caches are a security and correctness surface: a cache hit skips the pipeline that enforces governance. Keys must include corpus version, access class, and policy version — otherwise the cache becomes a leak channel and a stale-answer source." **Why:** treats performance as a systems property, not a feature.

## The pattern behind all eight

Every trap offers a shortcut: a default answer, a tool loyalty, a magic number, a polite agreement. The recovery is always the same move — **name the decision procedure, name the layer, name the measurement**. If you hear yourself giving a one-word answer to a design question, that's the trap springing.
