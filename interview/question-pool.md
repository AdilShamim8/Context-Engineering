# Question Pool — Drill Without Answers

> 60 practice questions with no model answers: this is the self-test companion to the [Q&A bank](qa-bank.md). Answer aloud, then verify against the bank or the cited chapter. Questions the [mock interview](mock-interview.md) can draw from at random. Mark your misses; anything missed twice joins the flashcard leeches.

## Part I — Foundations (Q1–Q8)

1. Define context engineering in one sentence, then list the component kinds from memory.
2. Your CFO asks why you can't "just use the 1M-token model and paste everything." Give the four-part answer.
3. Why do budget decisions need token *estimates* rather than character counts, and when must estimates be replaced by exact counts?
4. A user complains the assistant "knows the wrong policy." Name the diagnostic procedure and its first step.
5. What is a swap test and what does it isolate?
6. Name three context failure modes and one mitigation each — in one line each.
7. What distinguishes trusted from untrusted components, and why does the distinction exist at all?
8. Explain "lost in the middle" to a non-technical stakeholder in two sentences.

## Part II — Knowledge and retrieval (Q9–Q18)

9. What fields belong in a corpus manifest, and what fails when each is missing?
10. Why does structure-aware chunking beat fixed-size windows, and when is it unavailable?
11. Walk through the small-vs-large chunk trade-off with one example question each way.
12. What does overlap buy, and what does it cost?
13. BM25 vs. embeddings: give two queries where each wins, and say why.
14. Why is RRF a good default fusion, in terms of what it does *not* need?
15. Filters vs. reranking: state the invariant line and give one example of each.
16. What does provenance enforce beyond citations? Name three mechanisms.
17. A document was updated but answers didn't change — list the five candidate causes in check order.
18. When is a vector database *not* justified? Give the decision procedure.

## Part III — Construction (Q19–Q28)

19. What makes a budget allocator "good"? Five properties.
20. Reserves vs. proportional allocation: pick one for a safety-critical system and defend it.
21. State the degradation order within a component kind, and what's never degradable.
22. Truncate vs. summarize vs. extract: match each to a component kind and justify.
23. Why is compression "always potentially lossy," and what's the measurement discipline that follows?
24. What are pinned facts and which technique guarantees them?
25. Progressive disclosure: what's its failure mode, and why is that a *representation* problem?
26. Why must cache keys in a governed system include more than the question? Name the inputs.
27. Why is semantic caching riskier than prefix caching? Give the failure example.
28. Recite the context lifecycle from memory, then say where each library module lives in it.

## Part IV — Memory and state (Q29–Q36)

29. History vs. memory vs. state: define each and name the conflation failure.
30. How do pinned constraints survive windowing, and what do they cost?
31. A user corrects themselves mid-conversation: what are the two engineering mechanisms that resolve it?
32. Design the three memory classes for a coding assistant and their write/TTL policies.
33. What must a memory system never do? Five rules.
34. Why is memory semi-trusted rather than trusted, and what screening applies on which path?
35. Why doesn't "put all memory in the context every time" work? Three reasons.
36. What is a findings ledger and what failure mode does it replace?

## Part V — Tools and agents (Q37–Q44)

37. What belongs in a tool definition vs. the system prompt, and what's the anti-pattern?
38. Tool outputs are unbounded: give the bounding options and when each fits.
39. Why is per-step assembly the agent design's core decision? What does transcript-forwarding cost?
40. What does a checkpoint contain, and what does resume *not* redo?
41. When are multiple agents justified, and what does isolation buy as a security property?
42. What is drift in a multi-step task, and what are the two responses?
43. Multimodal: name two budget changes and one new injection channel.
44. Why do captions/OCR count as "derived representations," and what do they inherit?

## Part VI — Security (Q45–Q51)

45. Explain prompt injection as a confused-deputy problem in two sentences.
46. Rank the four defense layers and say why instructions are last.
47. What does fail-closed mean, and what does it look like in `provenance.py`?
48. Why can nothing in context be secret? What follows for system prompts?
49. What's an authorization pair, and why does it test more than access control?
50. Canary strings: what are they and which redaction failure do they catch?
51. Why must deletion cascade to caches to count as deletion?

## Part VII — Evaluation (Q52–Q57)

52. Name the five golden categories and the regression each catches.
53. Why is "generate cases from system outputs" an anti-pattern?
54. What makes an assertion good (behavioral) vs. brittle (string equality)?
55. Recite the ablation protocol's five steps.
56. Give three "metrics that lie" and their honest replacements.
57. What do you log, never log, and why is structure-not-content the rule?

## Part VIII — Production (Q58–Q60)

58. Design a degradation ladder for a RAG system and say what's never on it.
59. RAG vs. long context vs. fine-tuning: give the decision procedure, not the loyalty.
60. Your quality score dropped 4 points after a deploy: the five-step investigation, in order.

## Scoring yourself

- 50+ answered cleanly aloud: interview-ready; rotate to mocks.
- 35–50: solid; the misses define your next spaced-repetition cycle.
- < 35: return to the curriculum parts behind the misses — *work* them (labs, code), don't re-read.
