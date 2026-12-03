# Compensation Conversation Notes (Context/LLM Engineering Roles)

> Interview prep includes the offer conversation. Notes on reading a context-engineering offer, not negotiation tactics in general.

## What this skill set prices at

Context engineering sits at the intersection of retrieval, evaluation, security, and platform work. Offers that price it as "prompt writing" underprice it; the comp conversation is where you place the work correctly: it is **systems engineering with a probabilistic component**, measured in reliability and cost, not prompt craft.

## Reading the offer

- **Title bands:** ask where "AI engineer / LLM engineer / context engineer" sits in the company's ladder — the band matters more than the adjective.
- **The evaluation story:** a company with golden suites and eval gates values the discipline; a company where "we A/B vibes it" will under-mentor and over-blame. Comp follows how the function is valued.
- **On-call shape:** context systems fail quietly (stale, leak, hallucinate). Ask who gets paged when quality drops — if the answer is "nobody notices," that's a quality-of-life and comp signal both.

## Anchoring with evidence

Your portfolio *is* the anchor: a repo where every claim resolves to a test, an ablation, a trace. The sentence that lands: "I bring the evaluation discipline that makes LLM features shippable — here are the artifacts." Artifacts beat adjectives in offer conversations just as they do in interviews.

## The questions that show seniority (and surface real comp)

1. "How is the context/LLM function funded — platform team or feature teams?" (headcount security)
2. "What does the golden suite / eval gate look like today?" (maturity, and your leverage to build it)
3. "What happened the last time the model or a provider changed under you?" (incident culture)
4. "Where does this role's comp band sit for someone who owns evaluation infrastructure?" (names your specialty)

## Red flags specific to this field

- "We'll figure out evals later."
- Prompt changes shipping without review or version control.
- "The model handles security fine" (no injection story).
- Comp heavily weighted to equity for a role that is fundamentally reliability engineering — the cash/equity mix should reflect the function, not the hype cycle.
