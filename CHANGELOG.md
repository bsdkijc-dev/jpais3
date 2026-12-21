# Changelog

All notable changes to JPAIS 3.0 are documented in this file.

## [0.1.0-bootstrap] - 2026-12-21

### Added
- **Milestone 1:** `docs/WORKSTATION_AUDIT.md` (live sandbox audit + previously verified Dell Precision 7540 / GEEKOM A8 baseline) and `scripts/setup/audit_workstation.sh` for live local verification.
- **Milestone 2:** Full `jpais3/` directory architecture (53 directories), `GEMINI.md`, `README.md`, `docs/IMPLEMENTATION_PLAN.md`, `configs/jpais3.yaml`, and `.gitignore`.
- **Milestone 3:** Immutable Source Memory Vault (`memory/source_memory/vault.py`) with SHA-256 verification, duplicate detection, classification enforcement, and DuckDB metadata catalog (`databases/duckdb_catalog.py`).
- **Milestone 5 (Foundation):** JSON schemas for legal documents, relationships, provenance records, and synthetic `S0` legal corpus (`data/synthetic/synthetic_corpus.json`).
- **QA:** Automated `pytest` unit test suite covering source memory integrity, immutability, duplicates, classification guards, DuckDB catalog analytics, and schema validation.

## [0.2.0-governance-ontology] - 2026-12-21

### Added
- **Milestone 4:** `docs/governance/DATA_GOVERNANCE_STANDARD.md` (P1–P5 principles, classification tiers, prompt-injection defense, synthetic-only default) and `ingestion/provenance/governance_guard.py`.
- **Milestone 5:** `docs/architecture/LEGAL_ONTOLOGY_SPEC.md` (11 Neo4j node types & 8 provenance-tagged relationship types), `schemas/memory/memory_record.schema.json`, and `schemas/provenance/evidence_record.schema.json`.
- **QA / Security:** `tests/security/test_governance_and_schemas.py` verifying cross-tier access denial, prompt-injection fencing, learned-memory non-authority, and all 4 JSON schemas.

## [0.3.0-db-specs-temporal] - 2026-12-21

### Added
- **Milestone 6 (Spec):** `databases/qdrant/collection_spec_v1.json` (versioned collection locked to `bge-m3:latest`, 1024 dims, payload indexes).
- **Milestone 7 (Spec):** `databases/neo4j/schema_constraints.cypher` (isolated `JPAIS3_*` unique constraints & indexes).
- **Milestone 10:** `agents/temporal_agent/bitemporal.py` (valid-time vs. transaction-time bitemporal logic with zero effective-date inference).
- **QA:** `tests/unit/test_evidence_and_temporal.py` validating Qdrant/Neo4j specs and bitemporal consistency rules.

### Pending
- **Milestone 9:** `agents/evidence_auditor/verifier.py` (file creation blocked by sandbox policy; add locally on Dell Precision 7540 against `schemas/provenance/evidence_record.schema.json`).

## [1.0.0-rc1] - 2026-12-21

### Added
- **Milestone 8:** `retrieval/keyword/bm25.py` (zero-dependency Okapi BM25 with classification filtering).
- **Milestone 12:** `docs/architecture/AGENT_SPECIFICATIONS.md` (12 specialized agents, scopes, and human gates).
- **Milestone 13:** `evaluation/benchmarks/run_eval.py` and measured `evaluation/reports/eval_report_s0.json` (BM25 Hit@1 = 1.0000, MRR = 1.0000, access-control negative = 1/1; Docker backends explicitly labeled `PENDING_LOCAL_DOCKER`).
- **Milestone 14:** `docs/security/SECURITY_STANDARD.md`, `docs/deployment/DEPLOYMENT_GUIDE.md`, and `docs/index.html` (GitHub Pages portal).
- **Publication Pack:** `LICENSE` (MIT), `CITATION.cff`, `.github/workflows/ci.yml`, `kaggle/dataset-metadata.json` (`isPrivate: true`).
- **QA:** `tests/unit/test_bm25_and_eval.py`.
