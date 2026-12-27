"""Agent Skills: discovery, validation, selection, progressive disclosure.

Implements the Agent Skills pattern (``SKILL.md`` + frontmatter +
``references/``) as a **read-only teaching system** aligned with the
public specification's core ideas: name/description as the cheap
activation surface, full instructions loaded on demand, references
loaded only when needed.

Security model — read this before extending:

- **Skills are data, never authority.** Nothing in this module executes
  skill scripts. A ``scripts/`` directory inside a skill is *listed* but
  never run; automatic execution of unknown skill code is the
  specification's headline risk and is simply out of scope here.
- **Path confinement.** Every referenced resource must resolve strictly
  inside the owning skill's directory (``resolve()`` + containment
  check). Traversal attempts (``../``) and symlink escapes are rejected
  with :class:`SkillPathError`.
- **Untrusted instructions.** A skill's SKILL.md is *content*: loaded as
  text within a token budget, never merged into trusted instructions.
  A malicious skill can at worst waste budget — and malformed metadata
  is rejected before selection.
- **Authorization.** :func:`load_reference` takes an ``allowed_tools``
  check hook the host application supplies; the registry itself grants
  nothing.

Selection is traced (:class:`SkillSelection`), evaluation is honest
(scoring is lexical overlap — a teaching heuristic, not semantic
understanding), and every operation is deterministic and offline.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from .tokens import heuristic_token_count

SKILL_FILE = "SKILL.md"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MAX_DESCRIPTION_CHARS = 500


class SkillError(Exception):
    """Base error for the skills subsystem."""


class SkillPathError(SkillError):
    """A referenced resource escaped the skill directory."""


class SkillValidationError(SkillError):
    """Skill metadata failed validation (malformed or unsafe)."""


@dataclass
class SkillMeta:
    """Discovered skill metadata — the cheap activation surface."""

    name: str = ""
    description: str = ""
    when_to_use: str = ""
    version: str = "0"
    path: Path = None
    references: list = field(default_factory=list)
    errors: list = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.errors

    def token_estimate(self) -> int:
        """Instruction-token estimate for budget-aware loading."""
        if self.path is None or not self.path.exists():
            return 0
        return heuristic_token_count(self.path.read_text(encoding="utf-8"))


def _parse_frontmatter(text: str) -> dict:
    """Parse the simple ``key: value`` frontmatter used by SKILL.md.

    Deliberately minimal: no YAML engine, no anchors, no includes — the
    attack surface of a metadata parser should be tiny.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    meta: dict = {}
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta


def _validate_meta(meta: SkillMeta) -> list:
    errors: list = []
    if not meta.name:
        errors.append("missing required field: name")
    elif not NAME_RE.match(meta.name):
        errors.append(f"invalid name {meta.name!r}: must match {NAME_RE.pattern}")
    if not meta.description:
        errors.append("missing required field: description")
    elif len(meta.description) > MAX_DESCRIPTION_CHARS:
        errors.append(
            f"description too long ({len(meta.description)} > {MAX_DESCRIPTION_CHARS})"
        )
    if meta.path is None:
        errors.append("missing path")
    return errors


def discover_skills(root) -> list:
    """Discover and validate every skill under ``root``.

    Invalid skills are returned with ``errors`` set and are excluded
    from selection — a malformed skill must never be *silently*
    selectable.
    """
    root = Path(root)
    metas: list = []
    if not root.is_dir():
        return metas
    for skill_md in sorted(root.glob(f"*/{SKILL_FILE}")):
        skill_dir = skill_md.parent
        meta = SkillMeta(path=skill_md)
        try:
            text = skill_md.read_text(encoding="utf-8")
        except OSError as exc:
            meta.errors.append(f"unreadable SKILL.md: {exc}")
            metas.append(meta)
            continue

        parsed = _parse_frontmatter(text)
        meta.name = parsed.get("name", "")
        meta.description = parsed.get("description", "")
        meta.when_to_use = parsed.get("when_to_use", "")
        meta.version = parsed.get("version", "0")

        references_dir = skill_dir / "references"
        if references_dir.is_dir():
            meta.references = sorted(
                p for p in references_dir.iterdir() if p.is_file()
            )

        meta.errors.extend(_validate_meta(meta))
        metas.append(meta)
    return metas


def _containment_check(skill_md: Path, target: Path) -> None:
    """Refuse any resource that resolves outside the skill directory."""
    skill_root = skill_md.parent.resolve()
    resolved = target.resolve()
    if skill_root not in resolved.parents and resolved != skill_root:
        raise SkillPathError(
            f"resource {target} escapes the skill directory {skill_root}"
        )


@dataclass
class SkillSelection:
    """One skill's selection outcome — the trace, not just the pick."""

    name: str
    score: float
    matched_terms: list
    meta: SkillMeta = field(repr=False, default=None)


def select_skills(task: str, metas: list, top: int = 3) -> list:
    """Rank valid skills against a task statement.

    Scoring is lexical overlap between the task and the skill's
    activation surface (name + description + when_to_use), normalized by
    task length. This is a *teaching heuristic*: cheap, transparent, and
    honest about not understanding meaning. Selection traces make the
    ranking explainable.
    """
    task_terms = set(re.findall(r"[a-z0-9]+", (task or "").lower()))
    if not task_terms:
        return []
    valid = [m for m in metas if m.valid]
    scored: list = []
    for meta in valid:
        surface = " ".join(
            [meta.name, meta.description, meta.when_to_use]
        ).lower()
        surface_terms = set(re.findall(r"[a-z0-9]+", surface))
        matched = sorted(task_terms & surface_terms)
        score = len(matched) / len(task_terms)
        if score <= 0.0:
            continue
        scored.append(SkillSelection(
            name=meta.name, score=round(score, 4),
            matched_terms=matched, meta=meta,
        ))
    scored.sort(key=lambda s: (-s.score, s.name))
    return scored[:top]


@dataclass
class LoadReport:
    """What a progressive-disclosure load actually cost."""

    loaded_chars: int = 0
    loaded_tokens: int = 0
    truncated: bool = False
    skipped_references: list = field(default_factory=list)

    def summary(self) -> str:
        state = "truncated" if self.truncated else "complete"
        return (
            f"instructions {state}: {self.loaded_tokens} tokens"
            + (f"; skipped refs: {', '.join(self.skipped_references)}" if self.skipped_references else "")
        )


def load_instructions(meta: SkillMeta, token_budget: int) -> tuple:
    """Load a skill's instructions within a token budget.

    Returns ``(text, LoadReport)``. Truncation is explicit and marked in
    the returned text — silent truncation is the failure mode Chapter 14
    exists to prevent.
    """
    if meta.path is None or not meta.path.exists():
        raise SkillError(f"skill {meta.name!r} has no readable SKILL.md")
    text = meta.path.read_text(encoding="utf-8")
    if heuristic_token_count(text) <= token_budget:
        return text, LoadReport(
            loaded_chars=len(text), loaded_tokens=heuristic_token_count(text)
        )
    # Truncate at the budget boundary with a visible marker.
    kept = text
    while heuristic_token_count(kept) > token_budget and kept:
        kept = kept[: max(0, int(len(kept) * 0.9))]
    marker = "\n\n…[truncated to fit skill budget]"
    return kept + marker, LoadReport(
        loaded_chars=len(kept),
        loaded_tokens=heuristic_token_count(kept),
        truncated=True,
    )


def load_reference(
    meta: SkillMeta, reference_name: str, token_budget: int, allowed=None
) -> tuple:
    """Load one reference resource, confined to the skill directory.

    ``allowed`` is a host-supplied predicate over resource names: the
    registry grants nothing itself — the host application defines which
    resources the current caller may read.
    """
    if meta.path is None:
        raise SkillError(f"skill {meta.name!r} has no path")
    if "/" in reference_name or ".." in reference_name or reference_name.startswith("."):
        raise SkillPathError(f"unsafe reference name: {reference_name!r}")
    target = (meta.path.parent / "references" / reference_name)
    _containment_check(meta.path, target)
    if not target.is_file():
        raise SkillPathError(f"reference not found: {reference_name!r}")
    if allowed is not None and not allowed(reference_name):
        raise SkillError(
            f"reference {reference_name!r} is not authorized for this caller"
        )
    text = target.read_text(encoding="utf-8")
    if heuristic_token_count(text) <= token_budget:
        return text, LoadReport(loaded_chars=len(text), loaded_tokens=heuristic_token_count(text))
    kept = text
    while heuristic_token_count(kept) > token_budget and kept:
        kept = kept[: max(0, int(len(kept) * 0.9))]
    return kept + "\n\n…[truncated to fit reference budget]", LoadReport(
        loaded_chars=len(kept), loaded_tokens=heuristic_token_count(kept), truncated=True
    )


def default_skills_root() -> Path:
    """The repository's ``skills/`` directory (package-relative)."""
    return Path(__file__).resolve().parents[2] / "skills"
