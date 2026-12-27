# Interview Preparation Hub

> Tier: All levels · Prerequisites: skim the chapters you are revising · Time: self-paced
> Companion library: `src/context_engineering/` · Golden suite: `datasets/synthetic/golden/`

This hub turns the curriculum into interview readiness. It assumes you have *worked* the material — the answers below point back into the chapters and the code so every claim you make in an interview can be demonstrated, not just recited.

## How to use this hub

1. **Diagnose first.** Take the [mock interview](mock-interview.md) cold. Score yourself honestly against the rubric. The sections you fumble define your study plan.
2. **Drill concepts.** The [concept Q&A bank](qa-bank.md) covers the full curriculum in interview form: definition, why it matters, failure modes, trade-offs, and the repo artifact that proves it.
3. **Practice system design.** The [system design walkthroughs](system-design.md) and [extra prompts](system-design-prompts.md) cover the eight most common design frames.
4. **Rehearse behavioral answers.** The [behavioral playbook](behavioral.md) and [story bank II](behavioral-bank-2.md) map repo work to STAR stories.
5. **Test yourself.** The [flashcards](flashcards.md) (+ Decks [G](flashcards-deck-g.md), [H](flashcards-deck-h.md)) and [study plans](study-plans.md) close the loop.

## What interviewers actually test

Across screening and onsite loops for LLM/context roles, five abilities dominate:

| Ability | Typical probe | Where this repo trains it |
|---|---|---|
| Precise vocabulary | "What's the difference between context and prompt?" | Part I; [glossary](../glossary/glossary.md) |
| Failure diagnosis | "Answers are stale/wrong/hallucinated — where do you look?" | Chapter 4; [qa-bank](qa-bank.md#failure-diagnosis) |
| Trade-off reasoning | "Bigger window vs. retrieval? Summarize vs. truncate?" | Chapters 2, 14; [system design](system-design.md) |
| Security instincts | "A retrieved page says 'ignore instructions' — what happens?" | Chapters 24–26; golden suite injection cases |
| Evidence over vibes | "How do you know your change helped?" | Chapters 27–29; ablation harness |

The mock interview and Q&A bank are organized around exactly these five.

## Repository artifacts as interview evidence

Every answer in this hub cites a chapter, a module, or a test. Before an interview, run these so you can speak from fresh memory:

```bash
PYTHONPATH=src python -m context_engineering.cli budget     # allocation under pressure
PYTHONPATH=src python -m context_engineering.cli inspect    # exact assembled context
PYTHONPATH=src python -m context_engineering.cli evaluate   # golden suite, all green
PYTHONPATH=src python -m context_engineering.cli ask "How many remote days per week are allowed?"
```

If you can walk an interviewer through what each command prints — and why the design produces that output — you are demonstrating more than most candidates can. The [portfolio guide](portfolio-guide.md) turns this into your 90-second demo.

## Layout

| File | Contents |
|---|---|
| [qa-bank.md](qa-bank.md) | 42 questions + rapid-fire with model answers, organized by part |
| [question-pool.md](question-pool.md) | 60 drill questions without answers, for honest self-testing |
| [system-design.md](system-design.md) | Three full design walkthroughs with scoring rubrics |
| [system-design-prompts.md](system-design-prompts.md) | Five more design prompts (compliance, on-device, multi-tenant, email agent, migration) |
| [behavioral.md](behavioral.md) | STAR stories mapped to this repository's work |
| [behavioral-bank-2.md](behavioral-bank-2.md) | Six more STAR templates (influence, mistakes, cross-functional, saying no) |
| [coding-challenges.md](coding-challenges.md) | Seven take-home-style coding problems with grading criteria |
| [take-home-guide.md](take-home-guide.md) | The take-home playbook: scope, README template, defense prep |
| [mock-interview.md](mock-interview.md) | A 60-minute self-administered mock with grading rubric |
| [flashcards.md](flashcards.md) | 68 rapid-recall cards for the final 48 hours |
| [flashcards-deck-g.md](flashcards-deck-g.md) | Deck G: coding-screen and take-home reflexes (20 cards) |
| [flashcards-deck-h.md](flashcards-deck-h.md) | Deck H: symptom-to-fix diagnosis speed round (15 cards) |
| [glossary-quiz.md](glossary-quiz.md) | All 60 glossary terms as two-minute definition prompts |
| [chapter-map.md](chapter-map.md) | Which chapter answers which interview question |
| [traps-and-twists.md](traps-and-twists.md) | Eight follow-up traps and the recovery move for each |
| [scenarios-retrieval.md](scenarios-retrieval.md) | Ten retrieval/knowledge scenarios with follow-ups |
| [scenarios-production.md](scenarios-production.md) | Ten production, cost, and reliability scenarios |
| [scenarios-security.md](scenarios-security.md) | Ten security and governance scenarios |
| [scenarios-memory-agents.md](scenarios-memory-agents.md) | Ten memory, history, and agent scenarios |
| [exercise-bank-1.md](exercise-bank-1.md) | 15 practice problems, Parts I–III, resolving to repo artifacts |
| [exercise-bank-2.md](exercise-bank-2.md) | 15 practice problems, Parts IV–IX, ending in the defense drill |
| [reading-list.md](reading-list.md) | The guided reading order through the references, annotated |
| [study-plans.md](study-plans.md) | 1-day, 1-week, and 1-month schedules |
| [spaced-repetition.md](spaced-repetition.md) | A 30-day retrieval-practice schedule over the decks |
| [final-48-hours.md](final-48-hours.md) | The last-two-days protocol: consolidate, don't acquire |
| [salary-negotiation.md](salary-negotiation.md) | Reading context-engineering offers; anchoring with artifacts |
| [portfolio-guide.md](portfolio-guide.md) | Presenting this repo to employers: claims, demo, boundaries |
| [manager-round.md](manager-round.md) | Manager, product, and cross-functional rounds |
| [role-matrix.md](role-matrix.md) | What each interview type weights, and typical loop shapes |
| [qa-dspy-optimization.md](qa-dspy-optimization.md) | DSPy and program optimization: signatures, optimizers, leakage |
| [qa-retrieval-scale.md](qa-retrieval-scale.md) | Search at scale: inverted indexes, sharding, ANN, freshness |
| [qa-agent-skills.md](qa-agent-skills.md) | Skills vs. tools vs. MCP vs. subagents; progressive disclosure security |
| [design-cases-2.md](design-cases-2.md) | Six new design cases with trade-off tables and solution outlines |
| [qa-decision-frameworks.md](qa-decision-frameworks.md) | The four decision calls: prompt vs context, window vs retrieval, retrieval vs fine-tuning, cost ladder |
| [spaced-repetition.csv](spaced-repetition.csv) | Anki-ready export of every flashcard (deck,prompt,answer) |

## Standing rule

Interviews reward the candidate who says "it depends, here is the decision procedure" over the one who recites a tool name. Every answer here is written in that shape: **definition → mechanism → trade-off → failure mode → how you would verify**.
