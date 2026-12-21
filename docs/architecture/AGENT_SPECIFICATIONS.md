# JPAIS 3.0 — 12-Agent Architecture Specification (Milestone 12)

Every agent operates with an explicit responsibility, Pydantic/JSON I/O schema, classification scope, audit logging, and human-approval gates. **No agent may independently publish legal documents or make judicial decisions.**

| # | Agent | Primary Responsibility | Default Tier Scope | Human Gate |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Source Guardian** | SHA-256 verification, duplicate detection, vault immutability | `public` (synthetic) | Required for restricted/confidential |
| 2 | **Document Intelligence** | Structural parsing into articles, clauses, passages | `public` (synthetic) | Required before moving to `approved/` |
| 3 | **Legal Ontology** | Proposes `JPAIS3_*` graph nodes & `AI_PROPOSED` edges | `public` (synthetic) | Required to promote to `HUMAN_VERIFIED` |
| 4 | **Temporal Intelligence** | Valid-time vs. transaction-time tracking (`effective_date: null` if absent) | `public` (synthetic) | Required for repeal/supersession edges |
| 5 | **Semantic Retrieval** | Queries versioned Qdrant collections locked to one embedding model | Caller tier | Logged per query |
| 6 | **Graph Intelligence** | Multi-hop Neo4j traversal filtering provenance status | Caller tier | Flags `AI_PROPOSED` paths |
| 7 | **Learned Memory Researcher** | Experimental MeMo-inspired candidate consolidation (`is_authoritative: false`) | Approved corpus | Required before dataset promotion |
| 8 | **Evidence Auditor** | Verifies 7 provenance fields; abstains when evidence is insufficient | Caller tier | Blocks ungrounded assertions |
| 9 | **Contradiction Analyst** | Flags textual, doctrinal, and temporal `CONFLICTS_WITH` candidates | Caller tier | Required to confirm legal conflict |
| 10 | **Policy Researcher** | Synthesizes research findings with inline passage provenance | Approved corpus | Review before briefing release |
| 11 | **Regulatory Drafter** | Drafts human-governed regulatory templates & options | Approved corpus | Mandatory human sign-off |
| 12 | **Evaluation Auditor** | Runs reproducible benchmarks reporting real measured metrics only | Synthetic `S0` | Approves release tags |
