# JPAIS 3.0 — Security Standard (Milestone 14)

## Mandatory Controls
1. **Least-Privilege Local Binding:** Qdrant (`127.0.0.1:6333`), Neo4j (`127.0.0.1:7687`), and Ollama (`127.0.0.1:11434`) bind exclusively to loopback (`127.0.0.1`). Remote access uses SSH tunneling only.
2. **Zero-Cost & Zero-Leakage:** No paid API keys, cloud GPUs, or automatic billing. Never transmit restricted or confidential judicial records to external AI services or public Git repositories.
3. **Secrets Hygiene:** `.env`, `*.key`, `*.pem`, `credentials*.json`, local databases, logs, and `data/source_vault/*` are excluded via `.gitignore`.
4. **Prompt-Injection Isolation:** Retrieved legal texts are wrapped with `<untrusted_source_document>` delimiters via `ingestion/provenance/governance_guard.py`; closing tags are escaped and override phrases trigger `requires_human_review = true`.
5. **Immutable Integrity:** Source documents are content-addressed with SHA-256 and verified on read; tampering raises `IntegrityMismatchError`.
6. **Human-Approval Gate:** Deleting data/databases, installing system packages/GPU drivers, opening firewall ports, pushing to GitHub, or uploading public Kaggle datasets require explicit human sign-off.
