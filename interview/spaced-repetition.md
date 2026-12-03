# Spaced Repetition Schedule

> A 30-day retrieval-practice plan over the [flashcard decks](flashcards.md) and the [Q&A bank](qa-bank.md). Spaced repetition works on *recall*, not recognition: answer aloud from memory before flipping, and treat "I knew that one" as a miss unless you said it.

## The mechanics (why this schedule is shaped this way)

- **Expanding intervals:** each concept returns at day 1 → 3 → 7 → 14 → 30. The first gap is short because unconsolidated knowledge decays fast; later gaps test durability.
- **Interleaving:** decks rotate across days rather than blocking (all retrieval cards, then all security). Interleaved practice is harder and sticks better — the difficulty is the mechanism.
- **Leeches exit the deck:** a card missed twice at any interval goes back to its chapter (see the flashcards' leech rule); drilling a concept you never consolidated just rehearses confusion.

## The 30-day table

| Day | Decks | Q&A bank focus | Active work (15 min) |
|---|---|---|---|
| 1 | A (foundations) | Part I, Q1–Q6 | Run `budget`, predict the drops |
| 2 | B (retrieval) | Part II, Q7–Q12 | Run Lab 07, fill predictions first |
| 3 | A + B | Rapid-fire 1–5 | Re-derive BM25 saturation on paper |
| 4 | C (construction) | Part III, Q13–Q18 | Run `inspect`, name every span |
| 5 | B + C | — | Lab 13, table B survival check |
| 6 | D (memory/agents) | Part IV–V, Q19–Q27 | Lab 17, predict the winner |
| 7 | A + C + D | Rapid-fire 6–10 | Assemble a bundle by hand, verify with code |
| 8 | E (security) | Part VI, Q28–Q31 | Read the injection golden cases; predict pass |
| 9 | B + E | — | Write one injection-adjacency case of your own |
| 10 | F (evaluation) | Part VII, Q32–Q36 | Run `evaluate`; say each case's category aloud |
| 11 | C + F | — | Run one ablation; write the hypothesis first |
| 12 | D + E + F | Rapid-fire all | Mock round 1+2 only |
| 13 | A + B (revisit) | Weak questions from log | 90-second stories × 3, aloud |
| 14 | All decks (fast pass) | — | Full mock if day ≤ 21 to interview |
| 15–17 | Missed cards only | Weak parts | Re-work (not re-read) the weakest part |
| 18 | C + D | Part III–IV rapid-fire | Explain findings ledger to a rubber duck |
| 19 | E + F | Part VI–VII rapid-fire | Rank the defense layers from memory |
| 20 | A + B + C | — | Design prompt P1 sketch, timed |
| 21 | D + E + F | — | Design prompt P2 sketch, timed |
| 22 | Missed cards | — | Fix the leeches at chapter level |
| 23–27 | One deck per day, rotating | One Q&A part per day | Show-me drill daily |
| 28 | All decks (fast) | Rapid-fire all | Full mock, fresh design prompt |
| 29 | Leeches only | Weak questions | 90-second stories × 6 |
| 30 | Rest + flash scan | — | Sleep beats cramming |

## Condensed versions

**Interview in 7 days:** days 1, 2, 4, 6, 8, 10, 12 of the table — the same order, compressed. Skip day 30's rest only if the interview is day 8.

**Interview in 48 hours:** flashcards decks A–F (one pass, aloud), rapid-fire round, the five failure modes (Q6, Q11, Q14, Q28, Q36), one design frame, three STAR stories. Nothing new on the final day — consolidation, not acquisition.

## Tracking

Print or copy this checklist; honesty is the only enforcement mechanism:

```text
Day 1  [A]  Day 2  [B]  Day 3  [A+B]  Day 4  [C]  Day 5  [B+C]  Day 6  [D]
Day 7  [A+C+D]  Day 8  [E]  Day 9  [B+E]  Day 10  [F]  Day 11  [C+F]
Day 12 [D+E+F]  Day 14 [all]  Day 18 [C+D]  Day 19 [E+F]  Day 20 [A+B+C]
Day 21 [D+E+F]  Day 28 [all]

Leeches sent back to chapters: ___________________________________
Mock scores (day 14 / day 28): ______ / ______
```

A rising mock score with flat flashcard speed means your recall is fine but your *assembly* (structuring answers) needs the mock's practice — weight the next cycle toward rounds 2–4.
