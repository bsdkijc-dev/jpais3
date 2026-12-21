# JPAIS 3.0 — Deployment & Publication Guide (Milestone 14)

## 1. Local Deployment (Dell Precision 7540)

Place the repository in an isolated sibling directory to preserve existing `jpais-core`, `jpais-governance-mvp`, and `jpais-jigis-v2`:

```bash
unzip jpais3_v1.0.0_rc1_ready.zip -d ~/JPAIS/projects/
cd ~/JPAIS/projects/jpais3
bash scripts/setup/audit_workstation.sh > docs/WORKSTATION_AUDIT_LOCAL.txt
python3 -m pytest -v
python3 evaluation/benchmarks/run_eval.py
```

## 2. Live Qdrant & Neo4j Integration (After Local Audit)

- **Qdrant:** Create collection `jpais3_passages_bge_m3_v1` using `databases/qdrant/collection_spec_v1.json`.
- **Neo4j:** Execute `databases/neo4j/schema_constraints.cypher` against `bolt://127.0.0.1:7687` (uses isolated `JPAIS3_*` labels).
- **Ollama:** Keep `qwen2.5:3b` + `bge-m3:latest` within the 4 GB Quadro T2000 VRAM ceiling.

## 3. Publication Commands (Run Only After Explicit Human Approval)

### GitHub & GitHub Pages (`main /docs`)
```bash
git remote add origin https://github.com/<your-account>/jpais3.git
git push -u origin main
git push origin v1.0.0-rc1
# In GitHub Settings → Pages: Source = Deploy from a branch, Branch = main, Folder = /docs
```

### Kaggle Private Dataset (`synthetic S0 only`)
```bash
kaggle datasets create -p kaggle/
```
Note: `kaggle/dataset-metadata.json` defaults to `"isPrivate": true`. Never change to public without confirming the folder contains synthetic `S0` data only.
