# Licensing Decision Document (owner action required)

> Status: **NO LICENSE HAS BEEN SELECTED.** This document compares the realistic options so the owner can decide; per mission rules and repository policy, no license is applied, changed, or claimed without explicit owner approval. Until a LICENSE file exists, the repository is **not** licensed for unrestricted third-party reuse: without a license, default copyright law reserves all rights to the owner, and "public on GitHub" does not mean "openly licensed."

## Why this needs a decision

- The ROADMAP's scope decision #1 has deferred licensing since the first release.
- Learners and educators keep asking whether they may reuse chapters, code, and labs.
- The mission requires the gap be documented, not acted on.

## Option comparison — code (`src/`, `scripts/`, `tests/`, labs, projects)

| Criterion | MIT | Apache-2.0 | BSD-3-Clause | (none — current) |
|---|---|---|---|---|
| Simplicity | ~170 words, universally understood | ~2,000 words + NOTICE workflow | Short, similar to MIT | Nothing to read |
| Patent grant | No explicit grant | **Explicit patent license + retaliation clause** | No explicit grant | None |
| Educational ecosystem fit | Most common for teaching repos | Common for larger projects (pytest, k8s) | Common in Unix-lineage tools | Discourages reuse |
| Attribution burden | Keep copyright + license text | Same + NOTICE; mark changes | Keep notice; mark changes | N/A |
| Copyleft risk | None (fully permissive) | None | None | N/A |
| One-line recommendation | **Simplest correct choice for a learning repo** | Best if patent comfort matters to corporate adopters | Equivalent to MIT in practice here | Keeps everyone asking |

## Option comparison — curriculum content (chapters, docs, cheatsheets, glossary)

| Criterion | CC-BY-4.0 | CC-BY-SA-4.0 | MIT for everything |
|---|---|---|---|
| Reuse with attribution | Yes | Yes | Legally murky for prose |
| Derivatives must stay open | No | Yes (share-alike) | N/A |
| Typical use | Course notes, OER materials | Wikipedia-style commons | Code repos |

A code license does not naturally cover educational prose; the common pattern for repos like this one is a **dual structure**: a code license (MIT or Apache-2.0) plus a content license (CC-BY-4.0) with a short `CONTENT_LICENSE.md` saying which paths each covers.

## Recommendation (for the owner, not applied)

1. **Code:** MIT — maximally simple for learners to copy `retrieval.py` into their own projects, which is the repository's whole point. If corporate patent comfort matters, Apache-2.0 is the equally defensible alternative.
2. **Curriculum content:** CC-BY-4.0 — educators may remix chapters with attribution.
3. **Structure:** add `LICENSE` (code) + `CONTENT_LICENSE.md` (prose paths listed explicitly), update README's license section and `pyproject.toml` classifiers, and record the decision date in CHANGELOG.

## What the owner must provide

A single approval message naming the chosen code license and content license. Until then, every README/license reference continues to state that no license has been selected, and no license file is committed.
