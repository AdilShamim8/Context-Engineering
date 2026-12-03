# Scenario Bank — Production, Cost, and Reliability

> Ten production scenarios in interview form. The [evaluation cheatsheet](../cheatsheets/evaluation.md) and Chapter 30's degradation ladder are the references.

1. **"p95 latency tripled after a 'retrieve more documents' change."** Move: per-stage traces; the change moved retrieval cost without moving selection quality (same winners, more candidates). Cap candidates or revert k; add a latency regression check to CI. Follow-up: "Why didn't the quality suite catch it?" — it measures answers, not cost; both belong in gates.

2. **"The corpus reindex job failed silently overnight; answers are stale."** Move: freshness as a hard signal — index age in traces, staleness alert, fail-loud posture for governed answers; rebuild and re-run the golden suite (version-keyed). Follow-up: "Should stale index serve?" — degrade to a banner ("policies as of DATE") or refuse for compliance-critical domains; never silently.

3. **"Costs doubled month-over-month and nobody knows why."** Move: token accounting per kind per stage (the auditor's view); usual suspects — history growth, tool-definition bloat, cache miss from reordering. Fix by structure (stable-prefix ordering, compression) before model tiering. Follow-up: "What's the cheapest fix that usually works?" — stable content first: it unlocks prefix caching for free.

4. **"A provider deprecated the model version; answers subtly changed."** Move: model changes are behavior changes — golden suite before/after, category-level diff; pin version in config; roll forward only with the suite green. Follow-up: "How do you prevent silent drift?" — scheduled eval runs against the live model, not just on deploy.

5. **"Users report the assistant 'hallucinates' on Fridays."** Move: pattern → data: what's different about Friday traffic (longer sessions? history accumulation?). Trace-level histogram by day; the classic cause is unmanaged history crossing a budget threshold mid-week. Follow-up: "What's the structural fix?" — history policy (window + summaries), not a prompt patch.

6. **"We need to ship a prompt change today; no time for full eval."** Move: prompts are config — minimum gate is the golden suite (it's fast because it's deterministic); if there's no suite, that's the emergency to declare, not the eval to skip. Follow-up: "What if the suite is green but users complain?" — the suite misses a category; capture the case from the complaint before touching anything.

7. **"An injected instruction reached production through a tool result."** Move: incident protocol — contain (permissions did their job?), preserve evidence, patch the layer that failed (screening pattern or boundary), add the adjacency golden case. Follow-up: "Who else needs to know?" — anyone whose tool results share the pattern; write the postmortem against the defense table, not the person.

8. **"The legal team must approve every prompt change now."** Move: lean in — that's governance working; make it cheap: versioned prompts, diffs in review, eval evidence attached per change. Follow-up: "How do you keep velocity?" — the eval evidence bundle makes approval a five-minute review, not a meeting.

9. **"Load test shows the screening stage is the bottleneck."** Move: measure the patterns' cost; precompute screening at ingestion (documents don't change per request) while user input stays per-request; never skip — safety stages aren't on the ladder. Follow-up: "What if you must cut something?" — cut an enhancement stage (rerank), not a safety stage; say the asymmetry out loud.

10. **"Management wants a chatbot on 'all our data' by end of quarter."** Move: scope the governed subset that can be defended (manifest, access classes, golden suite), ship that, and name the rest as phased ingestion with the same gates. Follow-up: "What's the risk you're flagging?" — ungoverned corpus = confident wrong answers at scale, which is worse than no chatbot.

**Drill:** answer three aloud with numbers (latency budgets, token counts, k values) — production credibility lives in the numbers.
