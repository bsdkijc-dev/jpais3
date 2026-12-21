# JPAIS 3.0 — Sovereign Legal Memory Intelligence

Source-grounded, reproducible legal intelligence infrastructure combining:

1. **Immutable Source Memory** (`memory/source_memory/`) — SHA-256 checksummed documents with provenance.
2. **Structural Legal Memory** (`memory/structural_memory/`) — Neo4j knowledge graph separating AI-proposed vs. human-verified edges.
3. **Semantic Vector Memory** (`memory/semantic_memory/`) — Qdrant versioned collections locked to a single embedding model per space.
4. **Experimental Learned Memory** (`memory/learned_memory/`) — MeMo-inspired rebuildable consolidation (never authoritative legal ground truth).

## Quickstart (Local Verification)

```bash
# 1. Run workstation read-only audit (on Dell Precision 7540)
bash scripts/setup/audit_workstation.sh

# 2. Run automated unit & schema validation tests
pytest -v

# 3. Verify DuckDB catalog ingestion with synthetic dataset
python3 -m databases.duckdb_catalog
```

## Status

- **Completed:** Milestone 1 (Sandbox Audit + Local Audit Script), Milestone 2 (Repository Bootstrap), Milestone 3 (Source Memory Vault + DuckDB Catalog + Synthetic S0 Dataset + Unit Tests), Milestone 5 Foundation (Core JSON Schemas).
- **Zero-Cost Policy:** 100% open-source local tooling. No paid APIs or cloud dependencies.
- **Data Policy:** Synthetic (`S0`) data only. Do not place confidential or restricted judicial records in public repositories.

See `docs/WORKSTATION_AUDIT.md` and `docs/IMPLEMENTATION_PLAN.md` for full details.
