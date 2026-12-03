# Lab 24 — Screening, Wrapping, and Redaction

> Time: ~35 minutes · Deterministic · Chapter tie-ins: 24, 25
> Success criterion: you can predict which texts get flagged, what blocking drops, and what redaction catches — before running

## Objective

Work the three security stages of the request path with your hands: **screening** (find injection patterns), **wrapping** (delimit untrusted content so it is data, not instructions), and **redaction** (catch PII before it reaches logs or a model boundary). Each has a distinct job; conflating them is the classic beginner error this lab exists to fix.

## Setup

```bash
PYTHONPATH=src python labs/lab-24-security-screening/experiment.py
```

The harness runs a synthetic attack corpus (all fictional) through the pipeline: benign policy text, three injection attempts of different shapes, a credential-bearing tool output, and a PII-bearing support ticket.

## Experiments

**Experiment 1 — what screening catches.** Predict which of the six texts produce findings and which severity. Run. For every miss, read the pattern list in `security.py` and name the pattern (or its absence) that explains the outcome. The honest headline: screening is *detection*, not a boundary — paraphrase evades it by design.

**Experiment 2 — label vs. block.** Run the same corpus under both screening policies (`label` keeps flagged content wrapped; `block` drops high-severity findings). Record what the assembled request loses under block, and write the one-sentence policy for when each is right (hint: evidence you must cite vs. tool output you can drop).

**Experiment 3 — the redaction boundary.** Predict which fields the redactor catches (emails, credentials, long digit runs) and which it misses (names, addresses — why?). Run the PII ticket through it. Then answer the lab's hard question: *where* in the pipeline should redaction sit — ingestion, assembly, or logging — and what does each placement cost (searchability, provenance, debuggability)?

## Deliverables

A three-row table (screen / wrap / redact) with: what it caught, what it missed, and the layer's honest limits — plus the placement paragraph from Experiment 3.

## Definition of success

You can state, with examples from your run: screening is probabilistic detection, wrapping is structural labeling, redaction is a boundary decision — and only the *permission layer* (not any of these) is the guarantee. If nothing surprised you, add a paraphrased injection the patterns miss and describe what has to contain it.
