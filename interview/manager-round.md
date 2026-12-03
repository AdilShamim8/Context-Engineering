# The Manager and Cross-Functional Round

> Context/LLM roles include non-coding rounds: the manager conversation, the product conversation, the "collaborate with legal" conversation. What they actually test, and the answers this repository's posture supports.

## What the manager round tests

**Judgment under ambiguity.** "The model behaves badly in production and nobody can reproduce it" — your answer is the debugging procedure (capture the assembled request, classify the layer, fix at the stage) plus the *managerial* half: write the incident down, add the case, make the next occurrence impossible to miss.

**Ownership boundaries.** "Model updated, answers subtly changed — whose fault?" Nobody's — the process's. Version pinning + eval gates make model changes *releasable events* instead of surprises; you present the guardrail, not a blame story.

**Mentorship instinct.** "A junior wants to add a prompt that fixes a symptom." Your move: teach the layer classification (Chapter 4) — is this a prompt problem or a context problem? — and convert their fix into either a tested prompt change or a pipeline fix, with the reasoning attached. The curriculum's structure IS the mentorship material.

## The product round

- **"Users say the assistant is dumb sometimes."** Translate to categories: which questions, which failure shapes (refusal? stale? distractor?) — the golden categories are a product taxonomy too.
- **"Can we promise answers are always right?"** No — promise *verifiability*: every answer cites its source and version, every gap is an honest refusal. Reliability language management can repeat in a board deck.
- **"Ship faster?"** The eval suite is the speed tool: it converts regressions from production incidents into PR comments.

## The legal/compliance conversation

You bring: nothing in context is secret; access classes enforced pre-assembly; deletion cascades; audit trails by query; prompts as versioned config. Those five sentences are why this discipline exists — compliance is a *feature of the architecture*, not a review gate at the end.

## Questions to ask them (seniority is bidirectional)

1. "Where do prompt and corpus changes get reviewed — and what gates them?"
2. "When the model changes under you, what breaks first, and how do you know?"
3. "Who owns the golden suite — and when did it last fail?"
4. "What's the access-control story for the corpus today?"

## The posture in one sentence

This repository's whole stance — every claim resolves to an artifact — is also the management posture: no adjectives without evidence, in code, in incidents, and in planning.
