"""Unit tests for M8 BM25 retrieval and M13 S0 evaluation harness."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from evaluation.benchmarks.run_eval import run_benchmark
from retrieval.keyword.bm25 import BM25Index


def test_bm25_filters_restricted_documents() -> None:
    corpus = json.loads((ROOT / "data/synthetic/synthetic_corpus.json").read_text(encoding="utf-8"))
    index = BM25Index(corpus)

    pub_hits = index.search("AI_PROPOSED human legal reviewer", allowed_classifications={"public"})
    assert all(h.document_id != "SYN-MEMO-2026-003" for h in pub_hits)

    res_hits = index.search("AI_PROPOSED human legal reviewer", allowed_classifications={"public", "restricted"})
    assert res_hits and res_hits[0].document_id == "SYN-MEMO-2026-003"


def test_eval_report_measures_bm25_and_marks_pending() -> None:
    report = run_benchmark()
    bm25 = report["measured_backends"]["bm25_keyword"]
    assert bm25["status"] == "MEASURED"
    assert bm25["positive_queries"] == 3
    assert bm25["access_control_negative_pass"] == "1/1"
    for key in ("vector_rag_bge_m3", "hybrid_rag", "graph_enhanced_neo4j", "combined_jpais_3"):
        assert "PENDING" in report["pending_backends"][key]
