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
