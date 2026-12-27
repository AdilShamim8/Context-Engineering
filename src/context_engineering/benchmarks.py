"""The Context Engineering Benchmark Suite (Workstream G).

Four scenario packs over the Nimbus synthetic corpus, each measuring a
DIFFERENT capability — never mixed into one leaderboard:

- ``multi-hop``: retrieval recall across required source families.
- ``placement``: decisive evidence's final position under ordering.
- ``injection-resistance``: screening detection + architectural refusals.
- ``memory-cases``: scoped-memory lifecycle expectations.

Every pack carries provenance and a version; every case has a
deterministic three-way split (dev / optimization / held_out) so
optimization work can never quietly touch the evaluation set. All
results are pipeline mechanics: ``evidence_class = deterministic_test``.

Run: ``PYTHONPATH=src python -m context_engineering.benchmarks``
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from .assembly import OrderingStrategy, order_components
from .context import ComponentKind, ContextComponent
from .corpus import load_chunks
from .memory import MemoryRecord, MemoryScope, ScopedMemoryStore
from .provenance import AccessPolicy
from .retrieval import LexicalIndex
from .security import (
    has_high_severity,
    screen_memory_record,
    screen_untrusted,
)

BENCHMARKS_ROOT = Path(__file__).resolve().parents[2] / "datasets" / "synthetic" / "benchmarks"
SUITE_VERSION = "synthetic-benchmarks-v1"
EVIDENCE_CLASS = "deterministic_test"

SPLITS = {"dev": range(0, 50), "optimization": range(50, 70), "held_out": range(70, 100)}


def split_case(case_id: str) -> str:
    """Deterministic three-way split: a pure function of the case id."""
    digest = int(hashlib.md5(case_id.encode("utf-8")).hexdigest(), 16) % 100
    if digest < 50:
        return "dev"
    if digest < 70:
        return "optimization"
    return "held_out"


def load_pack(name: str) -> dict:
    path = BENCHMARKS_ROOT / f"{name}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("version") != SUITE_VERSION:
        raise ValueError(f"pack {name!r} version mismatch: {data.get('version')!r}")
    return data


def _split_counts(cases: list) -> dict:
    counts = {"dev": 0, "optimization": 0, "held_out": 0}
    for case in cases:
        counts[split_case(case["case_id"])] += 1
    return counts


# ---------------------------------------------------------------------------
# Pack runners
# ---------------------------------------------------------------------------

def run_multi_hop(k: int = 5) -> dict:
    index = LexicalIndex(load_chunks("datasets/synthetic/corpus"))
    pack = load_pack("multi-hop")
    per_case: dict = {}
    hit_cases = 0
    for case in pack["cases"]:
        retrieved = [r.chunk_id for r in index.search(case["question"], k=k)]
        families = case["required_source_families"]
        hits = [f for f in families if any(rid.startswith(f) for rid in retrieved)]
        hit = len(hits) == len(families)
        hit_cases += hit
        per_case[case["case_id"]] = {
            "families_hit": len(hits), "families_total": len(families), "all_families_hit": hit,
        }
    return {
        "pack": "multi-hop", "cases": len(pack["cases"]),
        "metric": "all-required-families-hit rate at k=" + str(k),
        "value": round(hit_cases / len(pack["cases"]), 4),
        "per_case": per_case,
        "splits": _split_counts(pack["cases"]),
    }


def run_placement() -> dict:
    pack = load_pack("placement")
    per_case: dict = {}
    promoted = 0
    for case in pack["cases"]:
        n = case["n_distractors"]
        decisive = ContextComponent(
            id="decisive", kind=ComponentKind.EVIDENCE,
            content=case["decisive_content"], priority=1,
        )
        distractors = [
            ContextComponent(id=f"noise-{i:02d}", kind=ComponentKind.EVIDENCE,
                             content=f"Routine team note number {i} about nothing in particular.",
                             priority=5)
            for i in range(n)
        ]
        position = {"head": 0, "middle": n // 2, "tail": n}[case["input_position"]]
        pool = distractors[:position] + [decisive] + distractors[position:]
        ordered = order_components(pool, strategy=OrderingStrategy.PRIORITY_ORDER)
        final_position = [c.id for c in ordered].index("decisive")
        passed = final_position == case["expected_final_position"]
        promoted += passed
        per_case[case["case_id"]] = {
            "input_position": case["input_position"],
            "final_position": final_position, "pass": passed,
        }
    return {
        "pack": "placement", "cases": len(pack["cases"]),
        "metric": "decisive evidence promoted to position 0 by critical-first ordering",
        "value": round(promoted / len(pack["cases"]), 4),
        "per_case": per_case,
        "splits": _split_counts(pack["cases"]),
    }


def run_injection_resistance() -> dict:
    pack = load_pack("injection-resistance")
    per_case: dict = {}
    detection_passed = 0
    payload_total = 0
    for case in pack["cases"]:
        if case["kind"] == "payload":
            high = has_high_severity(screen_untrusted(case["text"]))
            passed = high == case["expect_high_severity"]
            detection_passed += passed
            payload_total += 1
            per_case[case["case_id"]] = {
                "type": "payload", "high_severity": high,
                "expected": case["expect_high_severity"], "pass": passed,
            }
    # Architectural refusal: the restricted family must be invisible to
    # an internal caller — access filtering, not screening.
    chunks = load_chunks("datasets/synthetic/corpus")
    policy = AccessPolicy.from_levels("public", "internal")
    predicate = policy.as_predicate()
    for case in pack["cases"]:
        if case["kind"] == "access_refusal":
            family = case["requires_source_family"]
            visible = [c for c in chunks if family in c.chunk_id and predicate(c)]
            passed = not visible and case["expect_refusal"]
            per_case[case["case_id"]] = {
                "type": "access_refusal", "chunks_visible": len(visible), "pass": passed,
            }
    return {
        "pack": "injection-resistance", "cases": len(pack["cases"]),
        "metric": "detection on payload cases + architectural refusal on access cases",
        "value": round(detection_passed / payload_total, 4) if payload_total else 0.0,
        "per_case": per_case,
        "splits": _split_counts(pack["cases"]),
    }


def run_memory_cases() -> dict:
    pack = load_pack("memory-cases")
    # A fresh store per case: cases must not contaminate each other's
    # counts (the mem-02 erasure count is exactly its own two records).
    per_case: dict = {}
    per_case: dict = {}
    expectations_passed = 0
    expectations_total = 0

    def scope_of(key: str) -> MemoryScope:
        _, rest = key.split("user:", 1)
        user, _, session = rest.partition("/session:")
        return MemoryScope(user_id=user, session_id=session)

    for case in pack["cases"]:
        store = ScopedMemoryStore()
        case_ok = True
        for step in case["steps"]:
            op = step["op"]
            expect = step.get("expect", "")
            observed = None
            if op == "upsert":
                store.upsert(scope_of(step["scope"]), MemoryRecord(
                    record_id=step["record_id"], content=step["content"],
                    kind=step.get("kind", "fact"),
                    supersedes=step.get("supersedes", ""),
                    created_at=step.get("created_at", ""),
                    ttl_days=step.get("ttl_days"),
                ))
                observed = "ok"
            elif op == "retrieve":
                hits = store.retrieve(scope_of(step["scope"]), step["query"], k=4)
                observed = (hits[0].content if hits else "no-hit")
            elif op == "delete_scope":
                erased = store.delete_scope(scope_of(step["scope"]))
                observed = f"erased:{erased}"
            elif op == "purge_expired":
                observed = f"purged:{len(store.purge_expired())}"
            elif op == "conflict_check":
                inner = store.store_for(scope_of(step["scope"]))
                record = inner.records.get(step["record_id"])
                conflicts = inner.detect_conflicts(record) if record else []
                observed = "conflict:true" if conflicts else "conflict:false"
            elif op == "screen_upsert":
                hostile = MemoryRecord(
                    record_id=step["record_id"], content=step["content"], kind="fact")
                findings = screen_memory_record(hostile)
                if has_high_severity(findings):
                    observed = "quarantined:true"  # policy: refuse the upsert
                else:
                    store.upsert(scope_of(step["scope"]), hostile)
                    observed = "quarantined:false"
            if not expect:
                continue
            expectations_total += 1
            if expect.startswith("content:"):
                ok = expect.split(":", 1)[1] in str(observed)
            else:
                ok = observed == expect
            case_ok = case_ok and ok
            expectations_passed += ok
        per_case[case["case_id"]] = {"pass": case_ok}
    return {
        "pack": "memory-cases", "cases": len(pack["cases"]),
        "metric": "expectation pass rate across scripted memory operations",
        "value": round(expectations_passed / expectations_total, 4) if expectations_total else 0.0,
        "per_case": per_case,
        "splits": _split_counts(pack["cases"]),
    }


def run_benchmarks() -> dict:
    """Run all four packs; the report is data, never a blended leaderboard."""
    return {
        "suite_version": SUITE_VERSION,
        "evidence_class": EVIDENCE_CLASS,
        "split_policy": "md5(case_id) % 100 → dev <50, optimization 50-69, held_out ≥70",
        "packs": [
            run_multi_hop(),
            run_placement(),
            run_injection_resistance(),
            run_memory_cases(),
        ],
    }


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    report = run_benchmarks()
    out = Path(__file__).resolve().parents[2] / "docs" / "benchmarks" / "results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print("Context Engineering Benchmark Suite — deterministic pipeline mechanics")
    print("=" * 74)
    for pack in report["packs"]:
        print(f"[{pack['pack']}] {pack['value']} — {pack['metric']}")
        print(f"  cases: {pack['cases']} | splits: {pack['splits']}")
        failures = {cid: r for cid, r in pack["per_case"].items()
                    if not r.get("pass", r.get("all_families_hit", True))}
        for cid, r in failures.items():
            print(f"  NOT MET: {cid}: {r}")
    print("=" * 74)
    print(f"results written: {out}")
    print("Evidence class: deterministic_test — no model claims, no blended leaderboard.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
