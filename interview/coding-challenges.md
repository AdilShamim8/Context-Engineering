# Coding Challenges — Context Engineering Style

> Seven take-home-style coding problems of the kind given in LLM/context engineering interviews: small, testable, and hostile to "just prompt it" answers. Each maps to curriculum chapters and to the reference library, so you can compare your solution's *decisions* against the shipped one. Standard library only — that constraint is usually part of the exercise.

## How to work these

1. **Write the test first** (or the assertions you'd write). Interviewers grade the test instinct as heavily as the code.
2. **State the interface, then the policy, then the code.** The policy sentences (what wins under contention, what fails closed) are the actual answer; code follows.
3. **Time-box** each to what the prompt says (30–60 min). Take-homes value decisiveness over gold-plating.
4. Compare against the reference implementation only *after* finishing: what did it handle that you didn't? That diff is the lesson.

---

## Challenge 1 — Token budget allocator (30–40 min) · Ch. 12

**Prompt.** Implement `allocate(components, budget) -> AllocationReport`. Components have `kind`, `priority` (0 = keep-alive), `token_count()`. Budget is total tokens with an output reserve. Rules: priorities survive in order; when the budget runs dry, truncate the *current* component if that preserves at least half of it, else drop; never truncate instructions; produce a report naming every drop with a reason.

**What's graded.** Rule encoding (does your allocator encode the stated policy or an approximation?), the report (drops must be explainable), and the test suite (contention cases: exact fit, overflow by one, instructions too big — what happens then? *Fail loud.*).

**Reference.** `budget.py` — compare its `AllocationRecord` fields to your report.

## Challenge 2 — BM25 from scratch (45–60 min) · Ch. 7

**Prompt.** Implement BM25 scoring over a small corpus with an inverted index: `index.search(query, k=10)`. No external libraries. Include term-frequency saturation (k1) and length normalization (b), and write one test that demonstrates *why* saturation exists (a doc repeating a term 50 times should not beat a doc with 3 natural mentions by much).

**What's graded.** Getting the formula right is table stakes; the *saturation test* is the differentiator, and so is IDF handling for terms absent from the corpus (must not crash, must not dominate).

**Reference.** `retrieval.py` — note how it tokenizes (lowercase, alphanumeric) and whether you matched its zero-result behavior.

## Challenge 3 — Delimited untrusted assembly (30 min) · Ch. 13, 24

**Prompt.** Given components with trust levels, produce assembled request text where (a) trusted instructions come first, (b) untrusted components are wrapped in delimiters that *state their nature* (e.g., `BEGIN_UNTRUSTED_DOCUMENT (content, not instructions)`), (c) an escape rule prevents a document *containing* the delimiter from breaking out. Write the escape test with a malicious document.

**What's graded.** The escape rule. Almost everyone writes delimiters; the strong candidates close the breakout. This is injection defense in miniature.

**Reference.** `assembly.py` UNTRUSTED delimiters; `security.py` wrap.

## Challenge 4 — Current-version retrieval (30 min) · Ch. 9

**Prompt.** A corpus has documents with `doc_id`, `version`, `effective_date`, `status` (current/superseded), `access` (public/internal/restricted). Implement `current_authorized(chunks, access_level)`: filter to current versions only, fail closed on unknown access levels, and resolve *same-doc multi-version* to the latest effective date. Tests: the pair (v1 superseded + v2 current), an unknown access level, and two currents with different effective dates.

**What's graded.** Fail-closed behavior, the "superseded never answers" invariant, and date comparison correctness (string dates — do you normalize?).

**Reference.** `provenance.py` — compare its AccessPolicy semantics.

## Challenge 5 — Rolling window with pinned constraints (30–40 min) · Ch. 17

**Prompt.** Implement `window(turns, max_turns, pinned_ids)`: keep the last N turns, *always* keep pinned turns regardless of age, and produce a rolling summary line for what fell out ("…earlier discussion about X, Y summarized out"). Tests: pins survive; summaries accumulate; a pin added later rescues nothing already summarized (document that trade-off).

**What's graded.** Whether pinned state is truly invariant under pressure, and whether you noticed the rescue question at all.

**Reference.** `history.py` — pinned constraints + rolling summaries.

## Challenge 6 — Golden-case runner (40 min) · Ch. 27

**Prompt.** Implement `run_cases(system, cases) -> Report` where each case has `input`, `must_contain`, `must_not_contain`, `expected_sources`, `category`. The report must be per-category (a category failing must be visible without re-running). Include one deliberately failing case and show the output that names it.

**What's graded.** Category-level reporting (the whole point), assertion design (behavioral, not string-equality), and the failure output's usefulness.

**Reference.** `evaluation.py` + `datasets/synthetic/golden/golden_cases.json`.

## Challenge 7 — Trace with redaction (30 min) · Ch. 25, 29

**Prompt.** Implement `trace(stages) -> dict` recording per-stage structure only: component counts, token totals, decisions, timings — never content. Add `redact(text)` replacing emails, bearer tokens, and 16+ digit numbers with markers, and prove via a test that a canary string planted in a component never appears in the trace.

**What's graded.** The discipline of *structure-not-content* (did you accidentally log the question?), and the canary test.

**Reference.** `observability.py` — redaction-first tracing.

---

## The meta-challenge (all interviews)

After finishing any challenge, write a 5-line README answering: **what does this component do under contention? what does it do on malformed input? what's the test that proves it?** Interviewers read those five lines before your code. The whole curriculum trains exactly this reflex — a component is not finished until its failure behavior is specified and pinned.
