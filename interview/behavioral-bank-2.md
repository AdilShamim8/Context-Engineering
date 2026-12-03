# Behavioral Story Bank II — Six More Scenarios

> Companion to the [behavioral playbook](behavioral.md): six additional STAR templates for question types the first bank doesn't cover. Same rules: substitute your specifics, keep a number in each, end with the lesson.

## Story 7 — Influencing without authority

**S:** A peer team kept pasting whole documents into prompts; their costs and latency doubled. **T:** Get them to adopt retrieval without a mandate. **A:** Ran their three worst queries through the budget explorer, showed the drop reports and the distractor evidence, then offered the retrieval predicate as a 20-line drop-in. **R:** They shipped it; their token cost fell by more than half; the drop report became their team's demo artifact. **Lesson:** show the mechanism and the numbers; mandates are the last resort, not the first.

## Story 8 — Working with an imperfect model

**S:** A model update subtly broke format adherence; downstream parsing failed on 8% of answers. **T:** Restore reliability without rolling back the whole release. **A:** Treated it as a context problem first: moved format requirements into a structured evidence block and constrained the responder's output frame; added format assertions to the suite; escalated the model regression separately with the failing cases. **R:** Parse failures dropped to zero on the new path; the vendor fixed the regression in their next version. **Lesson:** engineer around model behavior you cannot control; report it precisely to those who can.

## Story 9 — Saying no (and being right to)

**S:** Leadership wanted "remember everything about users" shipped for a launch. **T:** Protect users and the system without blocking the launch. **A:** Proposed the three-class memory model with TTLs and re-confirmation; demonstrated the failure mode (a stale "remembered" preference producing a wrong personalized answer) with a two-session test; shipped launch-critical single-session memory, phased the rest. **R:** Launch shipped; the phased memory landed a quarter later with no incidents. **Lesson:** "No" lands when it arrives with a design that gives them what they actually need.

## Story 10 — Learning the hard way (a real mistake)

**S:** I shipped a cache keyed only on the question text. **T:** (Own it.) **A:** In review, a teammate asked what happens when two users with different access classes ask the same question — the cache served one user the other's answer in a test I then wrote. **R:** Governance keys shipped before any production traffic; the leak test is now part of the template. **Lesson:** I review my own designs by asking "who does this break for?" — that question found the bug review didn't.

## Story 11 — Cross-functional communication

**S:** Legal flagged the assistant's answers as unverifiable. **T:** Give them verifiability without a content review queue. **A:** Showed them the trace: question → evidence (source, version, access class) → answer, with the manifest's governance fields. Proposed the compliance framing: every answer is auditable by query. **R:** They accepted traces-as-audit; the review queue was never built. **Lesson:** translate your architecture into the other function's native concern — for legal, that's provenance.

## Story 12 — The long grind (sustained quality)

**S:** Our golden suite passed 12/12 for months; confidence was high and drifting into complacency. **T:** Keep the suite honest. **A:** Instituted a quarterly "suite must fail" exercise: try to construct a case the current suite misses (from support tickets, from adversarial reading). Each quarter added 1–3 cases that *did* fail — and each failure had caught a real gap before users did. **R:** The suite grew from 12 to 14 cases in the curriculum's own history (gc-13/14 came from exactly this exercise). **Lesson:** a suite that has never failed is unproven; schedule the hunt for its gaps.
