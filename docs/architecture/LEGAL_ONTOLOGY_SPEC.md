# JPAIS 3.0 — Legal Ontology Specification

**Version:** 1.0.0  
**Status:** Active (Milestone 5)  
**Database Target:** Neo4j Community Edition (`JPAIS3` label prefix to isolate from existing JPAIS v1/v2 graphs)

---

## 1. Core Node Types

| Node Label | Purpose | Mandatory Properties |
| :--- | :--- | :--- |
| `LegalDocument` | Authoritative or synthetic source document | `document_id`, `document_version`, `source_uri`, `sha256_checksum`, `classification`, `recorded_at` |
| `LegalProvision` | Specific article, section, paragraph, or clause | `provision_id`, `document_id`, `citation_label`, `text_hash` |
| `LegalPrinciple` | Doctrinal or statutory legal principle | `principle_id`, `name`, `jurisdiction` |
| `LegalIssue` | Legal question or dispute topic | `issue_id`, `title`, `domain` |
| `LegalArgument` | Structured party or policy argument | `argument_id`, `summary`, `provenance_status` |
| `Evidence` | Passage-level evidentiary support | `evidence_id`, `document_id`, `passage_id`, `sha256_checksum` |
| `JudicialReasoning` | Court reasoning chain linked to evidence | `reasoning_id`, `document_id`, `passage_id`, `verification_status` |
| `Institution` | Court, agency, tribunal, or legislature | `institution_id`, `name`, `jurisdiction` |
| `LegalEvent` | Promulgation, amendment, repeal, or ruling event | `event_id`, `event_type`, `valid_at`, `recorded_at` |
| `PolicyRecommendation` | Human-governed regulatory/policy proposal | `recommendation_id`, `title`, `approval_status` |
| `ResearchFinding` | Analytical output with traceable citations | `finding_id`, `claim_class`, `verification_status` |

---

## 2. Core Relationship Types

| Relationship | Semantics | Provenance Rule |
| :--- | :--- | :--- |
| `CITES` | Document/provision references another authority | Requires `evidence_document_id`, `evidence_passage_id`, `provenance_status` |
| `AMENDS` | Modifies target document/provision | Requires explicit bitemporal `valid_from` when stated in source |
| `REPEALS` | Revokes target document/provision | Requires explicit `valid_from` and source passage |
| `SUPERSEDES` | Replaces prior version or guidance | Preserves prior node; never deletes history |
| `INTERPRETS` | Explains or construes a provision/principle | Distinguish `AI_PROPOSED` vs `HUMAN_VERIFIED` |
| `APPLIES` | Applies rule or precedent to an issue/event | Must link to passage-level evidence |
| `DERIVES_FROM` | Tracks lineage of findings/memories | Mandatory for learned-memory candidates |
| `CONFLICTS_WITH` | Flags doctrinal, temporal, or textual tension | Must preserve both conflicting sources |

---

## 3. Provenance Separation Rule

Every edge carries `provenance_status` in `{"AI_PROPOSED", "HUMAN_VERIFIED", "REJECTED"}`. Queries supporting authoritative legal analysis must filter explicitly for `provenance_status = 'HUMAN_VERIFIED'` unless conducting exploratory research clearly labeled as AI-proposed.
