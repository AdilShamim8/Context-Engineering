# Study Plans

> Three schedules calibrated to time-until-interview. Each ends with a re-mock so progress is measured, not felt. If you are between plans (say, 10 days), run the 1-week plan and use the leftover days for a second mock cycle.

## Before you start: the diagnostic

Whatever the timeline, take the [mock interview](mock-interview.md) **first**, cold. Your weakest round — not the calendar — defines your priorities. The plans below assume the diagnostic is done and its three weakest questions are written at the top of your study log.

**Study log template** (any notebook or file; date every entry):

```text
[date] Mock score: __/54. Weakest: 1) __ 2) __ 3) __
[date] Worked: <chapters/labs/code>. One thing I could not do before today: __
[date] Flashcard leeches: <card numbers>. Returned to chapters: __
```

## Plan 1 — One month (the honest build)

Four weeks, ~1 hour/day. This plan re-works the curriculum, because interview answers built on unworked material collapse under the first follow-up.

**Week 1 — Foundations + retrieval (Parts I–II).**
Chapters 1–9 with `budget`/`inspect` CLI exploration; Lab 07 (chunking/retrieval parameters); read the golden suite and name each case's category. Q&A bank: Part I–II questions aloud. Deliverable: explain, from the `inspect` output, why each component survived the budget.

**Week 2 — Construction + memory (Parts III–IV).**
Chapters 10–19; Lab 13 (ordering/compression); work the three-session conflict theater in Ch. 18's exercises. Q&A bank: Part III–IV aloud. Deliverable: run one ablation (compression on/off) and write a three-sentence verdict with a category-level claim.

**Week 3 — Security + evaluation (Parts V–VII).**
Chapters 20–29; the security test lab project; read `test_pipeline_hardening.py` and annotate each test with the failure it pins. Q&A bank: Part V–VII aloud. Deliverable: walk through the 12 golden cases and state, before running, which will refuse.

**Week 4 — Production + capstone + integration (Parts VIII–IX + mock cycles).**
Chapters 30–39; run the capstone end to end (`ask`, `evaluate`, `--show-trace`); Q&A bank rapid-fire + all flashcards daily. **Re-mock on day 26**, score, target the two weakest questions for the final days. Final 48 hours: flashcards + the show-me drill only — no new material.

## Plan 2 — One week (the sharpening)

Assumes the curriculum was worked once; you are converting knowledge into interview performance. ~2 hours/day.

- **Day 1:** Mock (diagnostic). Q&A bank Part I–II aloud. Flashcards Decks A–B until clean.
- **Day 2:** System design P1 (RAG) with timer, self-scored against the rubric. Fix gaps from the rubric's weak column. Deck C.
- **Day 3:** Q&A bank Part III–IV aloud. Lab 13 re-run prediction-first. One ablation, written verdict. Deck D.
- **Day 4:** Security deep pass: Ch. 24 + security test lab + injection golden cases. Q&A Part V–VI aloud. Behavioral: pick and rehearse six STAR stories, 90-second and 4-minute versions. Deck E.
- **Day 5:** System design P2 (agent context). Evaluation deep pass: Ch. 27–28; explain every golden case category with an example. Deck F.
- **Day 6:** Full re-mock, fresh design prompt (P3). Grade honestly; list residual gaps.
- **Day 7 (light):** Residual gaps only, then flashcards + show-me drill. Sleep beats cramming — say it and do it.

## Plan 3 — One day (the triage)

You interview tomorrow. Triage: what yields the most improvement in ~6 focused hours.

- **Hour 1 — Mock Round 1+2 only** (vocabulary + diagnosis cases). Score ruthlessly; list misses.
- **Hour 2 — The five failure modes.** Stale, distractor, lost-in-middle, injection, refusal-regression: for each, one sentence of mechanism + one of fix location. (Q6, Q11, Q14, Q28, Q36.)
- **Hour 3 — One design frame.** Read the universal frame; sketch P1's context inventory and degradation ladder from memory; compare and patch.
- **Hour 4 — Your stories.** Three STAR stories minimum (diagnosis, security, disagreement-with-evidence), each with a number and a lesson, rehearsed aloud.
- **Hour 5 — Rapid-fire + flashcard leeches.** The Q&A bank's rapid-fire round and every card you have ever missed twice.
- **Hour 6 (optional) — Show-me drill.** Run the four CLI commands; predict each output first. Then stop.

The one-day plan is honest triage: it will not build foundations, and it should not try. Its goal is that your *existing* knowledge comes out structured — the definition-mechanism-tradeoff-failure-verification shape that every model answer in the [Q&A bank](qa-bank.md) uses.

## For interviewers of candidates (the reverse prep)

If you are on the other side of the table hiring for LLM/context roles, this hub works as an interview kit: Round 1 = the vocabulary questions; Round 2 = the five diagnosis cases (they discriminate sharply on architectural vs. prompt-patch instincts); Round 3 = one design prompt with the rubric; the "show me" drill maps to a practical screen. The five-category golden suite is also the fastest candidate filter: ask them to name what a RAG eval suite must cover — "ordinary, conflict, no-evidence, authorization, injection" is the hire-me answer.
