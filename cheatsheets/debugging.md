# Debugging Cheatsheet — Wrong Answer to Fixed Stage

> Chapter 4's procedure in one page, cross-linked to every diagnostic instrument in the repo.

## The procedure (never skip step 1)

1. **Capture the assembled request** (`inspect` / `ask --show-context`) — the ground truth of what the model received.
2. **Classify the layer:** prompt (unclear instruction) · context (missing/stale/buried/contradictory evidence) · model (capability) · application (surrounding logic) · evaluation (the test is wrong).
3. **Swap-test the suspicion:** gold evidence in → fixed? retrieval. Gold evidence in → still wrong? model or assembly.
4. **Trace the stage where the right information died** (`ask --show-trace`): filtered (access), outranked (selection), truncated (budget), buried (ordering), unlabeled (assembly).
5. **Fix at that stage. Pin with a case.** A fix without a test is a reroll.

## Symptom → stage table

| Symptom | First suspect | Instrument |
|---|---|---|
| Stale answer | Version filter / index rebuild | trace + manifest |
| Wrong-but-cited answer | Selection/distractors | selection trace |
| Buried known-good evidence | Ordering | inspect spans |
| Refusal on answerable Q | Access levels / screening | trace refusal reason |
| Over-claim beyond evidence | Responder threshold | coverage score |
| Category regressed silently | Recent change diff | golden suite, per category |

## The honesty rules

- Never fix by prompt-patch what belongs in a filter (invariants) — that's how instruction essays accumulate.
- Never debug from the user's question; debug from the assembled request.
- A green suite after a fix proves the fix; a green suite before the bug proves nothing about it.

## When it's actually the model

Only after gold-context swap tests still fail: the failure is capability-shaped (reasoning, format adherence), not information-shaped. Then: model tier, prompt decomposition, or task redesign — and the golden case documents *why*.
