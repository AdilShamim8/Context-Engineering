"""Context debugging — see what the pipeline decided, and what changed.

Workstream B's debugging gap: when an answer goes wrong you need two
views. ``dump_allocation`` renders one allocation's full decision table
(component fates, tokens, reasons). ``diff_allocations`` renders the
BEFORE/AFTER between two runs — which components entered, which were
dropped, which shrank — so a regression becomes a readable diff instead
of a re-reading of the whole pipeline.

These utilities are read-only views over :class:`AllocationResult`
objects; they never re-run allocation, never mutate components, and are
safe to call from REPLs, tests, and the CLI.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .budget import AllocationResult

_ACTIONS = ("included", "truncated", "dropped")


def dump_allocation(result: AllocationResult, show_content: bool = False) -> str:
    """Render one allocation result as a line-per-component debug view."""
    lines = [
        f"allocation: {result.total_allocated} tokens allocated, "
        f"{len(result.dropped_ids)} dropped, {len(result.records)} records"
    ]
    by_id = {c.id: c for c in result.selected}
    for rec in result.records:
        note = f"  reason: {rec.reason}" if rec.reason and rec.action != "included" else ""
        lines.append(
            f"  [{rec.action:>9}] {rec.component_id:<26} "
            f"{rec.tokens_included}/{rec.tokens_original} tok "
            f"priority={rec.priority}"
        )
        if note:
            lines.append(note)
        if show_content and rec.component_id in by_id:
            content = by_id[rec.component_id].content
            snippet = content[:60] + "…" if len(content) > 60 else content
            lines.append(f"              {snippet!r}")
    return "\n".join(lines)


def dump_component(component) -> str:
    """Render one component's full metadata view (see ``describe()``)."""
    info = component.describe()
    header = f"{info['id']} [{info['kind']}/{info['trust']}]"
    pairs = [f"{k}={v}" for k, v in info.items() if k not in ("id", "kind", "trust")]
    return header + "\n  " + "\n  ".join(pairs)


@dataclass
class AllocationDiff:
    """What changed between two allocations of the same component pool."""

    added: list = field(default_factory=list)        # (component_id, action, tokens)
    removed: list = field(default_factory=list)       # (component_id, old action, tokens)
    shrunk: list = field(default_factory=list)        # (component_id, before, after)
    grew: list = field(default_factory=list)          # (component_id, before, after)
    fate_changes: list = field(default_factory=list) # (component_id, before, after)

    @property
    def empty(self) -> bool:
        return not (self.added or self.removed or self.shrunk or self.grew or self.fate_changes)

    def summary(self) -> str:
        if self.empty:
            return "no differences between allocations"
        parts = []
        if self.added:
            parts.append(f"+{len(self.added)} added: " + ", ".join(cid for cid, _, _ in self.added))
        if self.removed:
            parts.append(f"-{len(self.removed)} removed: " + ", ".join(cid for cid, _, _ in self.removed))
        if self.shrunk:
            parts.append(f"~{len(self.shrunk)} shrunk: " + ", ".join(
                f"{cid} {before}>{after}" for cid, before, after in self.shrunk))
        if self.grew:
            parts.append(f"~{len(self.grew)} grew: " + ", ".join(
                f"{cid} {before}>{after}" for cid, before, after in self.grew))
        if self.fate_changes:
            parts.append(f"!{len(self.fate_changes)} fate changes: " + ", ".join(
                f"{cid} {a}->{b}" for cid, a, b in self.fate_changes))
        return " | ".join(parts)


def diff_allocations(before: AllocationResult, after: AllocationResult) -> AllocationDiff:
    """Compare two allocation results by component id.

    The debugging workflow this supports: allocate under configuration A,
    allocate the same bundle under configuration B, and read the diff to
    understand exactly what the configuration change bought or cost.
    """
    b = {r.component_id: r for r in before.records}
    a = {r.component_id: r for r in after.records}
    diff = AllocationDiff()

    for cid, rec in a.items():
        if cid not in b:
            diff.added.append((cid, rec.action, rec.tokens_included))
            continue
        old = b[cid]
        if old.action != rec.action:
            diff.fate_changes.append((cid, old.action, rec.action))
        if rec.tokens_included < old.tokens_included:
            diff.shrunk.append((cid, old.tokens_included, rec.tokens_included))
        elif rec.tokens_included > old.tokens_included:
            diff.grew.append((cid, old.tokens_included, rec.tokens_included))

    for cid, rec in b.items():
        if cid not in a:
            diff.removed.append((cid, rec.action, rec.tokens_included))

    return diff
