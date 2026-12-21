"""JPAIS 3.0 — DuckDB Metadata, Analytics & Profiling Catalog."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import duckdb


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS source_documents (
    document_id VARCHAR NOT NULL,
    document_version VARCHAR NOT NULL,
    source_uri VARCHAR NOT NULL,
    title VARCHAR NOT NULL,
    sha256_checksum VARCHAR NOT NULL UNIQUE,
    byte_size BIGINT NOT NULL,
    classification VARCHAR NOT NULL,
    verification_status VARCHAR NOT NULL,
    publication_date VARCHAR,
    effective_date VARCHAR,
    expiration_date VARCHAR,
    recorded_at VARCHAR NOT NULL,
    is_synthetic BOOLEAN NOT NULL,
    PRIMARY KEY (document_id, document_version)
);
"""


def init_catalog(db_path: Path) -> duckdb.DuckDBPyConnection:
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(db_path))
    conn.execute(SCHEMA_SQL)
    return conn


def sync_records(conn: duckdb.DuckDBPyConnection, records: Iterable[dict]) -> int:
    count = 0
    for rec in records:
        conn.execute(
            """
            INSERT OR IGNORE INTO source_documents (
                document_id, document_version, source_uri, title, sha256_checksum,
                byte_size, classification, verification_status, publication_date,
                effective_date, expiration_date, recorded_at, is_synthetic
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                rec["document_id"],
                rec["document_version"],
                rec["source_uri"],
                rec["title"],
                rec["sha256_checksum"],
                rec["byte_size"],
                rec["classification"],
                rec["verification_status"],
                rec.get("publication_date"),
                rec.get("effective_date"),
                rec.get("expiration_date"),
                rec["recorded_at"],
                bool(rec.get("is_synthetic", True)),
            ],
        )
        count += 1
    return count


def catalog_summary(conn: duckdb.DuckDBPyConnection) -> dict:
    total = conn.execute("SELECT COUNT(*) FROM source_documents").fetchone()[0]
    by_class = conn.execute(
        "SELECT classification, COUNT(*) FROM source_documents GROUP BY classification ORDER BY classification"
    ).fetchall()
    missing_effective = conn.execute(
        "SELECT COUNT(*) FROM source_documents WHERE effective_date IS NULL"
    ).fetchone()[0]
    return {
        "total_documents": total,
        "by_classification": {k: v for k, v in by_class},
        "missing_effective_date": missing_effective,
    }


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    manifest = root / "data" / "source_vault" / "manifest.jsonl"
    conn = init_catalog(root / "databases" / "jpais3_catalog.duckdb")
    if manifest.exists():
        rows = [json.loads(line) for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]
        sync_records(conn, rows)
    print(json.dumps(catalog_summary(conn), indent=2))
