---
name: Bug report
about: Something in the curriculum, code, or docs behaves incorrectly
title: "[bug] "
labels: bug
assignees: ""
---

**What happened?** A clear description of the incorrect behavior. If it's a factual error in a chapter, quote the exact sentence.

**What did you expect?** The behavior you believe is correct, and (if you know) the chapter, module, or doc that contradicts it.

**How to reproduce**

```bash
# Commands, in order, with the exact arguments (PYTHONPATH=src ... etc.)
```

If the issue is in chapter content: which file and section.

**Environment**

- OS:
- Python version (`python --version`):
- How you ran the code (editable install / `PYTHONPATH=src` / plain script):

**Evidence** (optional but fast-tracks fixes)

- Test output / traceback:
- Output of `python scripts/check_curriculum.py` (if a chapter is missing/mismatched):
- Output of `python scripts/check_links.py` (if a link is broken):

**Checklist**

- [ ] I searched the existing issues for a duplicate.
- [ ] The reproduction is minimal (no corpus/data beyond what the repo ships).
