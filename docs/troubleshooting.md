# Troubleshooting Guide

> The failures learners and contributors actually hit, with the diagnosis procedure for each. Order matters: every fix below starts with "what you should see" so you can locate yourself before changing anything. For conceptual questions ("why does the allocator drop X?"), the chapters remain the source of truth.

## Setup and import problems

**`ModuleNotFoundError: No module named 'context_engineering'`**

The library lives under `src/` and is not installed by default. Pick one:

```bash
pip install -e .          # recommended: enables the CLI and tests everywhere
export PYTHONPATH=src     # or prefix every command (works for labs/CLI/tests)
```

The lab harnesses in `labs/` self-add `src/` to `sys.path` when run from the repository root, so `python labs/lab-XX/experiment.py` works without either — but only from the root.

**`python -m context_engineering.cli` prints usage but `context-engineering` is not found**

The console script comes from the editable install. Either `pip install -e .`, or use the module form (`python -m context_engineering.cli ...`) which needs only `PYTHONPATH=src`.

**Tests fail with import errors while the CLI works**

Two different Pythons. Check that pytest runs under the same interpreter you installed into: `python -m pytest tests/ -q` (not bare `pytest`) avoids the most common PATH mismatch.

## Test and check failures

**`check_links.py` reports a broken link I just added**

Links resolve relative to the file containing them (`docs/x.md` linking `CURRICULUM.md` needs `../CURRICULUM.md`). Anchor-only (`#section`) and external links are skipped. If the target file is planned but not yet written, the checker is correct and CI will fail until it exists — create the file or remove the link.

**`check_curriculum.py` reports a mismatch**

Two directions: *promised but missing* (CURRICULUM.md links a chapter file that doesn't exist — restore the file or fix the map) and *exists on disk but missing from CURRICULUM.md* (you added `chapters/NN-part/chapter-XX-name.md` without registering it — add the row). Both must agree; the checker enforces the contract.

**`unittest discover` finds nothing / pytest finds everything**

The suite runs under both runners. If `unittest` finds nothing, you are probably not in the repository root (discovery starts at the current directory), or a `tests/__init__.py` is missing after a refactor.

**Golden suite fails on a case that used to pass**

Before anything else: did the corpus change? Golden cases are versioned with the corpus (`datasets/synthetic/golden/`), so a corpus edit without re-running the suite is the #1 cause. Then check which *category* failed — the failure shape names the stage (refusal failing = access path; citation missing = provenance; conflict case wrong = version selection).

## Behavior surprises (the curriculum's living lessons)

**The assistant refuses a question that has an answer**

Work the chain: does the caller's access level allow the source (`--access`)? Is the document the *current* version (superseded versions never answer)? Did screening drop the evidence (`--screening block`)? Honest refusals are usually correct behavior — verify against the manifest before assuming a bug.

**The budget drops a component I consider critical**

Allocation is priority-ordered with a degradation sequence (truncate → drop); instructions and safety components are never dropped. If your component was dropped, either its priority loses to higher claims in this configuration, or the budget genuinely cannot fit it. Read the drop report — every drop names its reason. If the reason is wrong, that's a real bug; file it with the report attached.

**Retrieval returns the superseded version above the current one**

Expected when scores tie or the old text is longer (BM25 length effects) — *version selection is a filter, not a ranking*. Ensure retrieval runs with the current-version predicate rather than post-hoc hoping the right version wins. This exact trap is Chapter 9's central lesson.

**Lab 17: the correction does not outrank the original**

That's the lesson, not a bug: lexical retrieval ranks by term overlap, so "Ada works on the platform infrastructure team" can outrank its correction. Supersession must be enforced structurally (filter superseded records at retrieval time), which is exactly the reconciliation the lab asks you to write.

## Contributing failures

**CI fails on the link check but passes locally**

CI checks the pushed tree; if you committed a link to a file and then the file's commit is still unpushed, remote CI sees a dangling link. Push the remaining commits (one-at-a-time contributors: this is why the checker is strict — keep index-first commits adjacent).

**pre-commit blocks a commit with "credential-shaped string staged"**

The scanner found a token-like string (GitHub/AWS/OpenAI shapes) in your staged diff. Remove it — never commit real credentials; synthetic fixtures should use clearly-fake values (`ghp_` + `EXAMPLE...` is still matched; use `test-token-123` shapes instead).

## Still stuck?

The diagnosis posture of the whole repository applies to itself: capture exactly what ran, what you expected, and what happened (`make all-checks` output is a good bundle), then open an issue with the bug template — reproduction beats description.
