// JPAIS 3.0 — Neo4j Community Edition Schema Constraints & Indexes (Isolated JPAIS3 prefix)
// Safe to run on existing Neo4j instances without touching JPAIS v1/v2 nodes.

CREATE CONSTRAINT jpais3_legal_doc_id IF NOT EXISTS
FOR (n:JPAIS3_LegalDocument) REQUIRE n.document_id IS UNIQUE;

CREATE CONSTRAINT jpais3_provision_id IF NOT EXISTS
FOR (n:JPAIS3_LegalProvision) REQUIRE n.provision_id IS UNIQUE;

CREATE CONSTRAINT jpais3_principle_id IF NOT EXISTS
FOR (n:JPAIS3_LegalPrinciple) REQUIRE n.principle_id IS UNIQUE;

CREATE CONSTRAINT jpais3_issue_id IF NOT EXISTS
FOR (n:JPAIS3_LegalIssue) REQUIRE n.issue_id IS UNIQUE;

CREATE CONSTRAINT jpais3_argument_id IF NOT EXISTS
FOR (n:JPAIS3_LegalArgument) REQUIRE n.argument_id IS UNIQUE;

CREATE CONSTRAINT jpais3_evidence_id IF NOT EXISTS
FOR (n:JPAIS3_Evidence) REQUIRE n.evidence_id IS UNIQUE;

CREATE CONSTRAINT jpais3_reasoning_id IF NOT EXISTS
FOR (n:JPAIS3_JudicialReasoning) REQUIRE n.reasoning_id IS UNIQUE;

CREATE CONSTRAINT jpais3_institution_id IF NOT EXISTS
FOR (n:JPAIS3_Institution) REQUIRE n.institution_id IS UNIQUE;

CREATE CONSTRAINT jpais3_event_id IF NOT EXISTS
FOR (n:JPAIS3_LegalEvent) REQUIRE n.event_id IS UNIQUE;

CREATE CONSTRAINT jpais3_policy_rec_id IF NOT EXISTS
FOR (n:JPAIS3_PolicyRecommendation) REQUIRE n.recommendation_id IS UNIQUE;

CREATE CONSTRAINT jpais3_finding_id IF NOT EXISTS
FOR (n:JPAIS3_ResearchFinding) REQUIRE n.finding_id IS UNIQUE;

CREATE INDEX jpais3_doc_classification IF NOT EXISTS
FOR (n:JPAIS3_LegalDocument) ON (n.classification);

CREATE INDEX jpais3_doc_effective_date IF NOT EXISTS
FOR (n:JPAIS3_LegalDocument) ON (n.effective_date);
