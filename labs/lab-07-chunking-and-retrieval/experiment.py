#!/usr/bin/env python3
"""Lab 07 — Chunking and Retrieval Experiments (runnable harness).

Companion to labs/lab-07-chunking-and-retrieval/README.md. Runs the four
experiments of the lab against the synthetic Nimbus corpus and prints a
report you can paste into your results table. Prediction-first rule: fill
in the PREDICTION_* constants BEFORE running, then reconcile.

Usage (from the repository root):

    PYTHONPATH=src python labs/lab-07-chunking-and-retrieval/experiment.py
"""

from __future__ import annotations

import os
import sys

# --- Prediction-first: write these before running (edit me!) -------------
PREDICTION_EXP1_SMALL = "smaller chunks: <write your prediction>"
PREDICTION_EXP1_LARGE = "larger chunks: <write your prediction>"
PREDICTION_EXP2_BOUNDARY = "structure-aware default: <write your prediction>"
PREDICTION_EXP3_VOCAB = "alias fix: <write your prediction>"
PREDICTION_EXP4_FUSION = "fusion changes winner for: <write your prediction>"
# ---------------------------------------------------------------------------

CORPUS_DIR = os.path.join("datasets", "synthetic", "corpus")

if __package__ in (None, ""):  # allow running without PYTHONPATH
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))

from context_engineering.corpus import load_chunks  # noqa: E402
from context_engineering.retrieval import (  # noqa: E402
    RetrievedChunk,
    LexicalIndex,
    rrf_fuse,
)

Q_REMOTE = "How many remote days per week are allowed?"
Q_VACATION = "What is the vacation carryover rule?"
Q_PTO = "What is the PTO carryover rule?"


def top3(index: LexicalIndex, query: str, k: int = 3) -> list[tuple[str, float]]:
    return [(r.chunk_id, round(r.score, 3)) for r in index.search(query, k=k)]


def run_experiment_1() -> None:
    print("=" * 70)
    print("EXPERIMENT 1 — chunk size (60 vs 400 words)")
    print(f"  PREDICTION (small): {PREDICTION_EXP1_SMALL}")
    print(f"  PREDICTION (large): {PREDICTION_EXP1_LARGE}")
    for size in (60, 400):
        chunks = load_chunks(CORPUS_DIR, max_words=size)
        index = LexicalIndex(chunks)
        n = len(chunks)
        print(f"  -- max_words={size}: {n} chunks")
        for q in (Q_REMOTE, Q_VACATION):
            print(f"      {q!r} -> {top3(index, q)}")


def run_experiment_2() -> None:
    print("=" * 70)
    print("EXPERIMENT 2 — the boundary failure (small vs structure-aware default)")
    print(f"  PREDICTION: {PREDICTION_EXP2_BOUNDARY}")
    small = LexicalIndex(load_chunks(CORPUS_DIR, max_words=60))
    default = LexicalIndex(load_chunks(CORPUS_DIR))
    for q in (Q_REMOTE, Q_VACATION):
        print(f"  {q!r}")
        print(f"      size-60  -> {top3(small, q)}")
        print(f"      default  -> {top3(default, q)}")
    print("  Your task: find a question whose answer sits at a size-60 seam")
    print("  (answer sentence split across two chunk ids), then compare above.")


def run_experiment_3() -> None:
    print("=" * 70)
    print("EXPERIMENT 3 — vocabulary mismatch (PTO vs vacation)")
    print(f"  PREDICTION: {PREDICTION_EXP3_VOCAB}")
    index = LexicalIndex(load_chunks(CORPUS_DIR))
    print(f"  before rewrite: {top3(index, Q_PTO)}")
    aliases = {"pto": "vacation"}
    rewritten = " ".join(aliases.get(w, w) for w in Q_PTO.lower().split())
    print(f"  rewritten query: {rewritten!r}")
    print(f"  after rewrite:  {top3(index, rewritten)}")


def run_experiment_4() -> None:
    print("=" * 70)
    print("EXPERIMENT 4 — fusion (BM25 + heading keyword ranker, RRF)")
    print(f"  PREDICTION: {PREDICTION_EXP4_FUSION}")
    chunks = load_chunks(CORPUS_DIR)
    index = LexicalIndex(chunks)

    def heading_ranker(query: str, k: int = 10) -> list:
        """A second 'retriever': rank chunks by heading-term overlap.

        Returns RetrievedChunk objects (score = matching terms) so the
        same rrf_fuse can merge it with BM25 output.
        """
        terms = [w for w in query.lower().split() if len(w) > 3]
        scored = [
            (c, sum(1 for t in terms if t in c.metadata.get("heading", "").lower()))
            for c in chunks
        ]
        scored = [(c, s) for c, s in scored if s > 0]
        scored.sort(key=lambda pair: (-pair[1], pair[0].chunk_id))
        return [RetrievedChunk(chunk=c, score=float(s)) for c, s in scored[:k]]

    for q in (Q_REMOTE, Q_VACATION, Q_PTO):
        bm25_results = index.search(q, k=10)
        bm25 = [r.chunk_id for r in bm25_results]
        kw_results = heading_ranker(q)
        kw = [r.chunk_id for r in kw_results]
        if not kw:
            print(f"  {q!r}: keyword ranker found nothing to fuse")
            continue
        fused = [r.chunk_id for r in rrf_fuse([bm25_results, kw_results])]
        winner_change = fused[0] != bm25[0] if fused else False
        print(f"  {q!r}")
        print(f"      bm25 top : {bm25[:3]}")
        print(f"      kw   top : {kw[:3]}")
        print(f"      fused    : {fused[:3]}  (winner changed: {winner_change})")


def main() -> None:
    if not os.path.isdir(CORPUS_DIR):
        sys.exit(f"Run from the repository root (corpus not found at {CORPUS_DIR!r})")
    run_experiment_1()
    run_experiment_2()
    run_experiment_3()
    run_experiment_4()
    print("=" * 70)
    print("Now fill the results table in the README: experiment, prediction,")
    print("observation, explanation. Miscalibration is the learning signal.")


if __name__ == "__main__":
    main()
