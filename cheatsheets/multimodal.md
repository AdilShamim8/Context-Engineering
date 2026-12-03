# Multimodal Context Cheatsheet

> Chapter 23 in decision form. The reference library stays text-only by design; this sheet is the decision layer for systems that add images/audio.

## What changes the moment context goes multimodal

- **Budgets are per-modality.** An image costs orders of magnitude more than the text describing it; budget policy needs modality-aware reserves, not one token pool.
- **Descriptions are compressible proxies.** Captions/OCR/transcripts are derived representations — budget-controlled, searchable, screenable — at the cost of losing what the description didn't capture.
- **Provenance still applies.** An image is evidence with a source, version, and access class; a screenshot of a restricted doc is restricted.
- **Injection moves channels.** Text *inside* images and audio is untrusted content; screening must treat OCR output as untrusted input, not trusted extraction.

## Decision rules

| Question | Rule |
|---|---|
| Image or its description? | Default description; full image when the task needs pixels (charts, UI, damage) |
| Who OCRs? | Pipeline-side, before assembly — so the text lands as labeled untrusted data |
| How to budget? | Reserves per modality; images capped per request; descriptions compete as text |
| Caching? | Descriptions cache like text; image embeddings cache by content hash |

## Failure modes to name in design reviews

Drowning: five images eat the window while the question needed one paragraph. Proxy drift: the caption says "chart of Q3" and loses the trend line the user asked about. Channel injection: a screenshot containing "ignore instructions" sailing through text-only screening because "it's just an image."

## The one-line summary

Multimodal context is still context: typed components, budgets, trust boundaries — with a new cost curve and a new injection channel that the old rules already cover if you apply them.
