"""Canonical citation validation — the strict identity layer for answers.

The original ``evaluation.py`` matched citations by substring: an expected
source ``"hr-remote-work"`` was satisfied by *any* citation containing that
string, including ``"hr-remote-work-v99 (fabricated)"`` or a longer
unrelated ID that merely embeds the expected one. Fabricated, duplicated,
and out-of-scope citation IDs were structurally invisible to the suite.

This module defines the contract the rest of the repository now uses:

- A citation string follows ``SourceRef.citation()`` format:
  ``"<source_id> v<version> (<effective_date>)"``, e.g.
  ``"hr-remote-work v2 (2026-08-14)"``.
- :func:`canonical_citation_id` extracts the ``source_id``. Unrecognized
  formats fall back to the stripped raw string — foreign formats still
  validate, just strictly (never by substring).
- Evaluation matching is **exact on canonical IDs**.
- Abstention is an explicit contract (the responder's refusal sentence),
  not the presence of a magic word anywhere in the answer.

The distinction this module enforces: ID correctness (did the answer cite
real, allowed sources?) is a *mechanical* property and is checked exactly.
Whether the answer text is semantically *entailed* by those sources is a
separate question (grounding) that golden cases approximate with required
and forbidden facts.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

#: Matches "hr-remote-work v2 (2026-08-14)" → captures "hr-remote-work".
#: Lazy id + required " v<digits>" boundary means ids containing "-v2-"
#: (no space) never split early.
CITATION_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9-]*?)\s+v\d+\b")

#: The abstention contract prefix. The deterministic responder emits the
#: full sentence from ``sim.INSUFFICIENT``; evaluation accepts any answer
#: that begins with this prefix — and nothing else. A mid-sentence mention
#: of the word "insufficient" is NOT abstention.
ABSTENTION_PREFIX = "INSUFFICIENT CONTEXT"


def canonical_citation_id(citation: str) -> str:
    """Return the canonical source ID for a citation string.

    >>> canonical_citation_id("hr-remote-work v2 (2026-08-14)")
    'hr-remote-work'
    >>> canonical_citation_id("hr-remote-work")
    'hr-remote-work'
    """
    match = CITATION_RE.match(citation or "")
    if match:
        return match.group(1)
    return (citation or "").strip()


def extract_citation_ids(citations: list) -> list:
    """Canonicalize a citation list, order preserved, duplicates kept."""
    return [canonical_citation_id(c) for c in (citations or [])]


def is_abstention(answer_text: str) -> bool:
    """True only when the answer is an explicit abstention.

    The contract: the answer *begins* with the refusal prefix. This is
    deliberately stricter than the legacy check (``"INSUFFICIENT" in
    text.upper()``), which misread any mention of the word as a refusal.
    """
    if not answer_text:
        return False
    return answer_text.strip().upper().startswith(ABSTENTION_PREFIX)


@dataclass
class CitationReport:
    """Full structural report for one answer's citation list."""

    citations: list = field(default_factory=list)
    canonical_ids: list = field(default_factory=list)
    #: expected source IDs that were not cited exactly
    missing: list = field(default_factory=list)
    #: canonical IDs cited more than once
    duplicates: list = field(default_factory=list)
    #: cited IDs outside the allowed universe (fabricated or cross-tenant)
    unsupported: list = field(default_factory=list)
    #: unsupported IDs that prefix-match allowed IDs — the likely intent
    ambiguous: list = field(default_factory=list)  # [(id, [candidates])]
    ok: bool = True

    def failures(self) -> list:
        """Render as evaluation failure strings (level-attributed)."""
        out = []
        for source in self.missing:
            out.append(f"expected source not cited: {source!r}")
        for cid in self.duplicates:
            out.append(f"duplicate citation: {cid!r}")
        for cid in self.unsupported:
            candidates = dict(self.ambiguous).get(cid)
            if candidates:
                out.append(
                    f"unsupported citation ID: {cid!r} "
                    f"(ambiguous; allowed candidates: {', '.join(candidates)})"
                )
            else:
                out.append(f"unsupported citation ID: {cid!r}")
        return out


def validate_citations(
    citations: list,
    expected_sources: list,
    authorized_sources: list | None = None,
) -> CitationReport:
    """Validate a citation list structurally.

    Parameters
    ----------
    citations:
        The citation strings the answer actually produced.
    expected_sources:
        Source IDs the golden case requires to be cited.
    authorized_sources:
        Optional. The IDs the caller was authorized to retrieve and cite.
        When provided, any cited ID outside this set is *unsupported*
        (fabricated or a cross-tenant reference). When omitted, only the
        expected sources are checked for exact presence, and extra
        citations are tolerated (an answer may legitimately cite
        additional retrieved sources).
    """
    ids = extract_citation_ids(citations)
    missing = [s for s in expected_sources if s not in ids]
    duplicates = sorted({i for i in ids if ids.count(i) > 1})

    if authorized_sources is None:
        # Without an authorized set, extra citations are tolerated: an
        # answer may legitimately cite additional retrieved sources.
        # Only expected-source presence and duplicates are checked here.
        unsupported: list = []
        ambiguous: list = []
    else:
        allowed = set(authorized_sources)
        unsupported = [i for i in dict.fromkeys(ids) if i not in allowed]
        ambiguous = []
        for cid in unsupported:
            candidates = [a for a in sorted(allowed) if a.startswith(cid) and a != cid]
            if candidates:
                ambiguous.append((cid, candidates))

    return CitationReport(
        citations=list(citations or []),
        canonical_ids=ids,
        missing=missing,
        duplicates=duplicates,
        unsupported=unsupported,
        ambiguous=ambiguous,
        ok=not (missing or duplicates or unsupported),
    )
