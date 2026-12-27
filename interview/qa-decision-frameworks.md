# Q&A — Decision Frameworks: the four calls interviewers actually probe

> Interview questions rarely ask "what is X"; they ask "when would you choose X over Y, and what does the choice cost?" These are the four decisions with the highest frequency and the highest confusion rate. Each has the same shape: the question, the framework, the cost of the wrong call, and the follow-up that catches hand-waving. Ties into the [Q&A bank](qa-bank.md) and [system design cases](system-design-prompts.md).

## F1. Context engineering vs. prompt engineering

**The question:** "What's the difference, and when does prompt work end and context work begin?"

**The framework:** Prompt engineering edits the *instruction layer* of one request. Context engineering owns *everything the model sees*: instructions, retrieved evidence, memory, history, tool outputs, budget, ordering, and their evaluation. The boundary: when the fix requires changing what information reaches the request — or how it is selected, budgeted, or secured — it is context engineering, even if it ships as a "prompt change."

**The interview-ready line:** "Prompt engineering is one lever on the instruction layer. Context engineering is the discipline that decides what the model knows, remembers, and is allowed to use — the instruction layer is maybe 10% of that."

**Cost of the wrong call:** Instruction essays. Teams keep patching the prompt because they don't own the assembly pipeline — the fix that was needed lived in retrieval, versioning, or budgeting.

**Follow-up that catches hand-waving:** "Name three things you'd fix before touching the prompt." Strong answers mention the assembled request, retrieval misses, and stale/authorized-source checks — in that order.

## F2. Long context vs. retrieval

**The question:** "Models have million-token windows. Is retrieval dead?"

**The framework:** Windows add *capacity*; retrieval supplies *selection*. Capacity is still rationed by cost and latency, diluted by attention (position effects grow with length — the lost middle widens), and unfiltered for access control. Retrieval remains the mechanism that decides what earns a place. The choice is budget-shaped: small corpora → put them in the window; governed, multi-tenant, or growing corpora → retrieve, filter, and cite. The research suite's E2 experiment exists precisely because length degradation is a real-model phenomenon, not a positional one.

**The interview-ready line:** "A bigger window changes what fits, never what's true: relevance, authorization, freshness, and cost still select — a million-token window without selection is a million tokens of dilution."

**Cost of the wrong call:** Dumping the corpus into the window: cost grows linearly, restricted documents ride along (no access control on raw dumps), and mid-context evidence effectively disappears.

**Follow-up:** "Your long-context answers got worse after a model upgrade — diagnose." (Answer: attention profile changed; re-run the position ablation, reorder critical content.)

## F3. Retrieval vs. fine-tuning

**The question:** "When do you fine-tune instead of retrieving?"

**The framework:** They solve different failure modes. Retrieval fixes *knowledge* problems (facts, versions, authorization — changing information). Fine-tuning fixes *behavior* problems (format, style, domain reasoning patterns). The decision tests: (1) does the information change faster than you can retrain? → retrieval; (2) is access control required per request? → retrieval; (3) is the gap in *how* the model works rather than *what* it knows? → fine-tuning or optimization (few-shot first — it's the cheap end of the same axis, as the DSPy track shows). Both need evaluation to decide; neither is a substitute for the other.

**The interview-ready line:** "Retrieval changes what the model knows; fine-tuning changes how it behaves. If the fix is a fact, retrieve it; if it's a style, train it; if you're not sure which you have, your evaluation is missing."

**Cost of the wrong call:** Fine-tuning facts into weights: stale on the next policy update, no per-request access control, retraining cost per change, and no citations — the model can't cite what it baked in.

**Follow-up:** "Give one case where fine-tuning beats retrieval." Strong answer: stable, public, format-heavy behavior — not your private, versioned policy corpus.

## F4. Latency and cost trade-offs

**The question:** "Your hybrid RAG pipeline is accurate but too slow and expensive. What do you cut first?"

**The framework:** The ladder, in order of what to shed: (1) **rerankers** — the last, most expensive stage; measure its lift on your miss set before defending it; (2) **retrieval depth** — k=10→k=5 halves downstream work if recall holds (measure the recall/precision curves, don't guess); (3) **caching** — semantic + exact caches keyed on (query, corpus version, access scope) kill repeated questions, which are most of production traffic; (4) **model tier** — small model for classification/routing, big for synthesis; (5) **context volume** — budget-driven selection beats window-stuffing on both axes at once. Never cut first: authorization, citations, or evaluation — those cuts are silent failures.

**The interview-ready line:** "Cost cuts in a defined order — reranker, depth, cache, tier, volume — and every cut names the quality metric it agreed to move. You shed stages; you never shed the measurement."

**Cost of the wrong call:** Cutting the cache and keeping the reranker, or shrinking k without checking recall — expensive pipelines get cheaper AND worse, and nobody can say which change did it because nothing was measured.

**Follow-up:** "What will you NOT cut, however bad the budget?" Authorization, provenance/citations, and the evaluation harness — the things whose failure is silent.

## How to drill these

Each framework → one breath for the line, one minute for the framework, one honest cost. Then flip them: given the cost, name the wrong call (interviewers love reversal questions). Pair with the [retrieval-at-scale Q&A](qa-retrieval-scale.md) and [spaced-repetition export](spaced-repetition.csv).
