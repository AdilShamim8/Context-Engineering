# Portfolio Guide — Making This Repo Work For You

> How to present this repository (and its capstone) to employers: what to link, what to demo live, and what claims it can support.

## What this repo proves, claim by claim

| Claim you can make | The artifact that backs it |
|---|---|
| "I implement retrieval from first principles" | `retrieval.py` (BM25, RRF) + its tests |
| "I design evaluation, not vibes" | 14-case golden suite, 5 categories, ablation harness |
| "I treat prompt injection as an engineering problem" | Layered defense + injection-adjacency cases + Lab 24 |
| "I build budgeted, inspectable context systems" | `budget.py`, `inspect` CLI, allocation reports |
| "I can defend any behavior with evidence" | Chapter 39's defense protocol; every CLI command traced |

## The 90-second demo (rehearse this exact sequence)

```bash
python -m pytest tests/ -q                      # 212 green, offline, deterministic
python -m context_engineering.cli ask "How many remote days per week are allowed?" --show-trace
python -m context_engineering.cli ask "What are the salary bands for engineering level 3?"        # refusal
python -m context_engineering.cli ask "What are the salary bands for engineering level 3?" --access restricted:hr-confidential
python -m context_engineering.cli evaluate      # 14/14, five categories
```

Narration that lands: "Everything you just saw ran offline — the determinism is deliberate, it makes the system testable. The refusal became an answer only when the caller's access class changed: that's access control as a pre-assembly filter, not a prompt. And the suite at the end is what gates every change."

## What NOT to claim

- "Production RAG at scale" — it's a reference implementation; say "first-principles implementation I can defend line by line," which is rarer.
- "I solved hallucination" — nobody has; you *engineered honest refusals and measured grounding*.
- Any model-behavior claim — the responder is deterministic by design; your claims are about the context system.

## Making it yours

Fork it, then make the capstone yours: a new governed domain (Chapter 39's frame), your golden cases, your ablation. A portfolio repo where the *capstone* is visibly yours beats a fork where only the commits are.
