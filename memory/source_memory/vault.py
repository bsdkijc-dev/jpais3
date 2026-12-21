"""JPAIS 3.0 — Immutable Source Memory Vault.

Preserves original legal source documents, enforces SHA-256 checksum integrity,
detects duplicates, separates access classifications, and blocks silent overwrites.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional


class AccessClassification(str, Enum):
    PUBLIC = "public"
    RESTRICTED = "restricted"
    CONFIDENTIAL = "confidential"


class VerificationStatus(str, Enum):
    SYNTHETIC_UNVERIFIED = "synthetic_unverified"
    HUMAN_VERIFIED = "human_verified"
    QUARANTINED = "quarantined"


@dataclass(frozen=True)
class SourceDocumentRecord:
    document_id: str
    source_uri: str
    title: str
    document_version: str
    sha256_checksum: str
    byte_size: int
    classification: AccessClassification
    verification_status: VerificationStatus
    publication_date: Optional[str]
    effective_date: Optional[str]  # Never inferred from publication_date without source support
    expiration_date: Optional[str]
    recorded_at: str  # Bitemporal transaction time (UTC ISO-8601)
    is_synthetic: bool = True

    def to_dict(self) -> dict:
        data = asdict(self)
        data["classification"] = self.classification.value
        data["verification_status"] = self.verification_status.value
        return data


class DuplicateDocumentError(ValueError):
    """Raised when attempting to ingest a document whose checksum or ID already exists."""


class IntegrityMismatchError(RuntimeError):
    """Raised when a stored document fails SHA-256 checksum verification."""


class ClassificationViolationError(PermissionError):
    """Raised when attempting to access a document above the caller's allowed tier."""


def compute_sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


class SourceMemoryVault:
    """Append-only, SHA-256-verified legal document vault."""

    def __init__(self, vault_dir: Path) -> None:
        self.vault_dir = Path(vault_dir)
        self.objects_dir = self.vault_dir / "objects"
        self.manifest_path = self.vault_dir / "manifest.jsonl"
        self.objects_dir.mkdir(parents=True, exist_ok=True)
        if not self.manifest_path.exists():
            self.manifest_path.touch()

    def _load_manifest(self) -> list[dict]:
        records: list[dict] = []
        with self.manifest_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        return records

    def ingest(
        self,
        *,
        document_id: str,
        source_uri: str,
        title: str,
        document_version: str,
        content: bytes,
        classification: AccessClassification = AccessClassification.PUBLIC,
        verification_status: VerificationStatus = VerificationStatus.SYNTHETIC_UNVERIFIED,
        publication_date: Optional[str] = None,
        effective_date: Optional[str] = None,
        expiration_date: Optional[str] = None,
        is_synthetic: bool = True,
    ) -> SourceDocumentRecord:
        checksum = compute_sha256(content)
        existing = self._load_manifest()

        for rec in existing:
            if rec["document_id"] == document_id and rec["document_version"] == document_version:
                raise DuplicateDocumentError(
                    f"Document {document_id} (version {document_version}) already exists in vault."
                )
            if rec["sha256_checksum"] == checksum:
                raise DuplicateDocumentError(
                    f"Duplicate content detected (SHA-256 {checksum[:12]}... matches {rec['document_id']})."
                )

        object_path = self.objects_dir / f"{checksum}.bin"
        if not object_path.exists():
            object_path.write_bytes(content)

        record = SourceDocumentRecord(
            document_id=document_id,
            source_uri=source_uri,
            title=title,
            document_version=document_version,
            sha256_checksum=checksum,
            byte_size=len(content),
            classification=classification,
            verification_status=verification_status,
            publication_date=publication_date,
            effective_date=effective_date,
            expiration_date=expiration_date,
            recorded_at=datetime.now(timezone.utc).isoformat(),
            is_synthetic=is_synthetic,
        )

        with self.manifest_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record.to_dict(), ensure_ascii=False) + "\n")

        return record

    def read_verified(
        self,
        document_id: str,
        *,
        allowed_classifications: set[AccessClassification],
    ) -> tuple[SourceDocumentRecord, bytes]:
        for raw in self._load_manifest():
            if raw["document_id"] == document_id:
                classification = AccessClassification(raw["classification"])
                if classification not in allowed_classifications:
                    raise ClassificationViolationError(
                        f"Access denied to {document_id} (tier={classification.value})."
                    )
                object_path = self.objects_dir / f"{raw['sha256_checksum']}.bin"
                content = object_path.read_bytes()
                actual_checksum = compute_sha256(content)
                if actual_checksum != raw["sha256_checksum"]:
                    raise IntegrityMismatchError(
                        f"Integrity failure on {document_id}: expected {raw['sha256_checksum']}, got {actual_checksum}."
                    )
                rec = SourceDocumentRecord(
                    document_id=raw["document_id"],
                    source_uri=raw["source_uri"],
                    title=raw["title"],
                    document_version=raw["document_version"],
                    sha256_checksum=raw["sha256_checksum"],
                    byte_size=raw["byte_size"],
                    classification=classification,
                    verification_status=VerificationStatus(raw["verification_status"]),
                    publication_date=raw.get("publication_date"),
                    effective_date=raw.get("effective_date"),
                    expiration_date=raw.get("expiration_date"),
                    recorded_at=raw["recorded_at"],
                    is_synthetic=raw.get("is_synthetic", True),
                )
                return rec, content
        raise KeyError(f"Document {document_id} not found in vault.")
