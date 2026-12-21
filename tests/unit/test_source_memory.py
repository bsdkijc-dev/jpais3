"""Unit tests for JPAIS 3.0 Source Memory Vault, DuckDB catalog, and JSON schemas."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from databases.duckdb_catalog import catalog_summary, init_catalog, sync_records
from memory.source_memory.vault import (
    AccessClassification,
    ClassificationViolationError,
    DuplicateDocumentError,
    IntegrityMismatchError,
    SourceMemoryVault,
)


def _load_synthetic_corpus() -> list[dict]:
    path = ROOT / "data" / "synthetic" / "synthetic_corpus.json"
    return json.loads(path.read_text(encoding="utf-8"))


def test_ingest_and_verify_synthetic_corpus(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    docs = _load_synthetic_corpus()
    assert len(docs) == 3

    for d in docs:
        rec = vault.ingest(
            document_id=d["document_id"],
            source_uri=d["source_uri"],
            title=d["title"],
            document_version=d["document_version"],
            content=d["text"].encode("utf-8"),
            classification=AccessClassification(d["classification"]),
            publication_date=d["publication_date"],
            effective_date=d["effective_date"],
            expiration_date=d["expiration_date"],
            is_synthetic=d["is_synthetic"],
        )
        assert len(rec.sha256_checksum) == 64

    rec, raw = vault.read_verified(
        "SYN-REG-2026-001",
        allowed_classifications={AccessClassification.PUBLIC},
    )
    assert rec.effective_date == "2026-04-01"
    assert b"SHA-256" in raw


def test_duplicate_detection(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    vault.ingest(
        document_id="SYN-DUP-1",
        source_uri="synthetic://dup/1",
        title="Original",
        document_version="1.0.0",
        content=b"Identical statutory text.",
    )
    with pytest.raises(DuplicateDocumentError):
        vault.ingest(
            document_id="SYN-DUP-2",
            source_uri="synthetic://dup/2",
            title="Duplicate content",
            document_version="1.0.0",
            content=b"Identical statutory text.",
        )


def test_checksum_tamper_detection(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    rec = vault.ingest(
        document_id="SYN-TAMPER-1",
        source_uri="synthetic://tamper/1",
        title="Integrity Test",
        document_version="1.0.0",
        content=b"Authoritative synthetic clause.",
    )
    object_path = vault.objects_dir / f"{rec.sha256_checksum}.bin"
    object_path.write_bytes(b"Tampered clause.")

    with pytest.raises(IntegrityMismatchError):
        vault.read_verified(
            "SYN-TAMPER-1",
            allowed_classifications={AccessClassification.PUBLIC},
        )


def test_classification_access_control(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    vault.ingest(
        document_id="SYN-SEC-1",
        source_uri="synthetic://restricted/1",
        title="Restricted Memo",
        document_version="1.0.0",
        content=b"Restricted synthetic memo.",
        classification=AccessClassification.RESTRICTED,
    )
    with pytest.raises(ClassificationViolationError):
        vault.read_verified(
            "SYN-SEC-1",
            allowed_classifications={AccessClassification.PUBLIC},
        )


def test_effective_date_never_inferred(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    docs = _load_synthetic_corpus()
    d = next(x for x in docs if x["document_id"] == "SYN-REG-2026-002")
    rec = vault.ingest(
        document_id=d["document_id"],
        source_uri=d["source_uri"],
        title=d["title"],
        document_version=d["document_version"],
        content=d["text"].encode("utf-8"),
        publication_date=d["publication_date"],
        effective_date=d["effective_date"],
    )
    assert rec.publication_date == "2026-05-15"
    assert rec.effective_date is None


def test_duckdb_catalog_sync_and_summary(tmp_path: Path) -> None:
    vault = SourceMemoryVault(tmp_path / "vault")
    records = []
    for d in _load_synthetic_corpus():
        rec = vault.ingest(
            document_id=d["document_id"],
            source_uri=d["source_uri"],
            title=d["title"],
            document_version=d["document_version"],
            content=d["text"].encode("utf-8"),
            classification=AccessClassification(d["classification"]),
            publication_date=d["publication_date"],
            effective_date=d["effective_date"],
            expiration_date=d["expiration_date"],
        )
        records.append(rec.to_dict())

    conn = init_catalog(tmp_path / "jpais3_test.duckdb")
    sync_records(conn, records)
    summary = catalog_summary(conn)
    assert summary["total_documents"] == 3
    assert summary["by_classification"] == {"public": 2, "restricted": 1}
    assert summary["missing_effective_date"] == 2
