# JPAIS 3.0 — Implementation Plan

**Architecture:** Sovereign Legal Memory Intelligence (Source · Structural · Semantic · Learned)  
**Infrastructure Policy:** Zero Additional Cost (local open-source stack only)  
**Placement:** `~/JPAIS/projects/jpais3/` (isolated from `jpais-core`, `jpais-governance-mvp`, and `jpais-jigis-v2`)

---

## Dependency Map

```text
M1 Workstation Audit
 └─► M2 Project Repository & Git Bootstrap
      ├─► M3 Source Memory Vault (SHA-256 + Immutability + DuckDB Catalog)
      │    ├─► M4 Data Governance (Classifications + Human Approval Gates)
      │    │    ├─► M5 Legal Ontology & JSON Schemas
      │    │    │    ├─► M6 Qdrant Semantic Memory (Versioned Collections)
      │    │    │    └─► M7 Neo4j Structural Memory (Provenance Edges)
      │    │    │         └─► M8 Hybrid Retrieval (BM25 + Vector + Graph)
      │    │    │              └─► M9 Evidence Verification Engine
      │    │    │                   └─► M10 Temporal Intelligence (Bitemporal)
      │    │    │                        └─► M11 Learned Memory Experiment (MeMo-inspired)
      │    │    │                             └─► M12 Agentic Legal Research (12 Agents)
      │    │    │                                  └─► M13 Evaluation & Benchmarking
      │    │    │                                       └─► M14 Documentation & Release
```

---

## Milestone Roadmap & Validation Criteria

| Milestone | Key Deliverables | Validation Criteria | Status |
| :--- | :--- | :--- | :--- |
| **M1** Workstation Audit | `docs/WORKSTATION_AUDIT.md`, `scripts/setup/audit_workstation.sh` | Live sandbox audit complete; local Dell verification script ready | **Done (Sandbox) / Local Re-Audit Pending** |
| **M2** Project Repository | Full `jpais3/` directory tree, `GEMINI.md`, `README.md`, `CHANGELOG.md`, `.gitignore`, local Git init | Clean Git commit; zero secrets; no conflict with existing JPAIS repos | **Done** |
| **M3** Source Memory | `memory/source_memory/vault.py`, `databases/duckdb_catalog.py`, synthetic corpus, unit tests | SHA-256 integrity, duplicate detection, immutable write protection, 100% passing unit tests | **Done** |
| **M4** Data Governance | Governance standard (`docs/governance/`), classification filters (`public`/`restricted`/`confidential`) | Unauthorized cross-tier access blocked by automated security tests | Next |
| **M5** Legal Ontology | JSON schemas under `schemas/` (document, relationship, memory, provenance) | Schema validation tests pass on valid & reject invalid payloads | Next (Foundation Seeded) |
| **M6** Qdrant Integration | Versioned `jpais3_passages_v1` collection config, `bge-m3` embedding ID lock, payload indexes | Connectivity test on Dell/GEEKOM `127.0.0.1:6333`; re-embedding reproducibility | Pending Local Docker |
| **M7** Neo4j Integration | Cypher constraints & provenance-tagged relationship builders (`jpais3_*`) | Distinguishes `AI_PROPOSED` vs `HUMAN_VERIFIED` edges | Pending Local Docker |
| **M8** Hybrid Retrieval | BM25 + Vector + Graph fusion + reranking pipeline | Identical synthetic query suite runs across all backends | Planned |
| **M9** Evidence Verification | Claim-to-passage traceability checker, abstention logic | Zero ungrounded citations; separates direct support vs inference | Planned |
| **M10** Temporal Intelligence | Bitemporal model (`valid_from`/`valid_to` vs `recorded_at`/`superseded_at`) | Never infers effective date from publication date without source support | Planned |
| **M11** Learned Memory | Experimental MeMo-inspired consolidation dataset builder (rebuildable from approved sources) | Model weights never treated as authoritative legal source | Planned |
| **M12** Agentic Research | 12 specialized agent specs & Pydantic I/O contracts | Each agent has strict access scope, logging, and human approval gates | Planned |
| **M13** Evaluation | Comparative benchmark: BM25 vs Vector vs Hybrid vs Graph vs Learned vs Combined | Actual measured metrics only — no fabricated scores | Planned |
| **M14** Release | Architecture spec, security standard, deployment guide, tagged local release | Full test suite passing; explicit approval before any GitHub push | Planned |

---

## Key Technical Risks & Mitigations

| Risk | Likelihood | Mitigation |
| :--- | :--- | :--- |
| **4 GB VRAM exhaustion on Quadro T2000** | High | Keep `qwen2.5:3b` + `bge-m3` (~2.9 GB); avoid concurrent heavy models; run batch indexing sequentially |
| **Collision with existing JPAIS v1/v2 containers** | Medium | Use sibling directory `~/JPAIS/projects/jpais3/` and `jpais3_*` collection/label prefixes |
| **Unverified dates or hallucinated legal citations** | High | Enforce strict schema validation (`effective_date: null` allowed when unspecified) + Evidence Auditor abstention |
| **Prompt injection in ingested documents** | Medium | Treat all document text as untrusted data; separate control instructions from retrieved passages |
| **Accidental leakage of non-public judicial data** | High | Synthetic corpus exclusively (`S0`); block external API uploads; enforce `.gitignore` rules for `data/staging/`, `data/quarantine/`, `.env` |
