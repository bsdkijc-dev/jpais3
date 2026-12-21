"""JPAIS 3.0 — Reproducible S0 Evaluation Benchmark Harness (Milestone 13).

Computes REAL measured retrieval metrics for BM25 on the synthetic S0 corpus.
Other backends (Vector RAG, Hybrid RAG, Graph-enhanced, MeMo-inspired Learned Memory,
and Combined JPAIS 3.0) are explicitly reported as PENDING_LOCAL_DOCKER rather than
fabricating unmeasured scores.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from retrieval.keyword.bm25 import BM25Index

EVAL_QUERIES = [
    {
        "query_id": "Q1",
        "query": "SHA-256 integrity digest digital filings",
        "expected_doc_id": "SYN-REG-2026-001",
        "allowed_classifications": ["public"],
    },
    {
        "query_id": "Q2",
        "query": "infer effective date publication date commencement clause",
        "expected_doc_id": "SYN-REG-2026-002",
        "allowed_classifications": ["public"],
    },
    {
        "query_id": "Q3",
        "query": "AI_PROPOSED human legal reviewer graph edges",
        "expected_doc_id": "SYN-MEMO-2026-003",
        "allowed_classifications": ["public", "restricted"],
    },
    {
        "query_id": "Q4",
        "query": "AI_PROPOSED human legal reviewer graph edges",
        "expected_doc_id": None,  # Must NOT return restricted doc when caller is public-only
        "allowed_classifications": ["public"],
    },
]


def run_benchmark() -> dict:
    corpus_path = ROOT / "data" / "synthetic" / "synthetic_corpus.json"
    corpus = json.loads(corpus_path.read_text(encoding="utf-8"))
    index = BM25Index(corpus)

    hits_at_1 = 0
    mrr_sum = 0.0
    access_guard_pass = 0
    access_guard_total = 0
    query_results = []

    for q in EVAL_QUERIES:
        results = index.search(
            q["query"],
            top_k=3,
            allowed_classifications=set(q["allowed_classifications"]),
        )
        top_ids = [r.document_id for r in results]
        expected = q["expected_doc_id"]

        if expected is None:
            access_guard_total += 1
            passed = "SYN-MEMO-2026-003" not in top_ids
            if passed:
                access_guard_pass += 1
            query_results.append({
                "query_id": q["query_id"],
                "type": "access_control_negative",
                "passed": passed,
                "returned_ids": top_ids,
            })
        else:
            rank = top_ids.index(expected) + 1 if expected in top_ids else None
            if rank == 1:
                hits_at_1 += 1
            if rank is not None:
                mrr_sum += 1.0 / rank
            query_results.append({
                "query_id": q["query_id"],
                "type": "positive_retrieval",
                "expected_doc_id": expected,
                "rank": rank,
                "returned_ids": top_ids,
                "top_score": results[0].score if results else 0.0,
            })

    n_pos = sum(1 for q in EVAL_QUERIES if q["expected_doc_id"] is not None)
    report = {
        "benchmark_version": "1.0.0-s0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "corpus": "data/synthetic/synthetic_corpus.json",
        "corpus_size": len(corpus),
        "measured_backends": {
            "bm25_keyword": {
                "status": "MEASURED",
                "positive_queries": n_pos,
                "hit_at_1": round(hits_at_1 / n_pos, 4),
                "mrr": round(mrr_sum / n_pos, 4),
                "access_control_negative_pass": f"{access_guard_pass}/{access_guard_total}",
            }
        },
        "pending_backends": {
            "vector_rag_bge_m3": "PENDING_LOCAL_DOCKER (requires Qdrant + Ollama bge-m3)",
            "hybrid_rag": "PENDING_LOCAL_DOCKER",
            "graph_enhanced_neo4j": "PENDING_LOCAL_DOCKER (requires Neo4j Community)",
            "memo_inspired_learned_memory": "PENDING_LOCAL_EXPERIMENT",
            "combined_jpais_3": "PENDING_LOCAL_DOCKER",
        },
        "query_details": query_results,
    }

    out_path = ROOT / "evaluation" / "reports" / "eval_report_s0.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    print(json.dumps(run_benchmark(), indent=2))
