---
name: Feature or content request
about: Propose a new chapter section, lab, project, tool, or interview-prep addition
title: "[feat] "
labels: enhancement
assignees: ""
---

**What are you proposing?** A chapter expansion, a new lab/project, a library capability, a cheatsheet, an interview-prep item — be specific.

**Which curriculum gap does it fill?** The chapter(s) or part(s) it extends, and the learner situation it serves ("after Lab 07, there's no exercise that demonstrates X").

**Why is it in scope?** This repository's scope is context engineering end to end (see `CURRICULUM.md`). Adjacent topics (general prompt collections, model training) live in the companion repositories. One sentence on why this belongs here.

**Sketch of the deliverable** (optional but persuasive)

- New/changed files you'd expect:
- Tests that would pin it (`tests/…`):
- Which golden-suite category (if any) it strengthens:

**Constraints you've checked**

- [ ] Runs offline, standard library only (or clearly marked optional dependency).
- [ ] Deterministic (or explicitly model-dependent and marked as such).
- [ ] No real user data; synthetic examples only (Nimbus or your own invention).
- [ ] Doesn't contradict existing chapters (or names the chapter it revises).

**Curriculum/effort estimate** (rough): S (< 1 page / < 50 LOC) · M (a section / a module) · L (a chapter / a lab).
