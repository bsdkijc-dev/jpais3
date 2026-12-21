"""Unit tests for M6/M7 database specs and M10 Bitemporal Legal Intelligence."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from agents.temporal_agent.bitemporal import BitemporalRule, validate_temporal_consistency


def test_qdrant_and_neo4j_specs_valid() -> None:
    qdrant_spec = json.loads((ROOT / "databases/qdrant/collection_spec_v1.json").read_text(encoding="utf-8"))
    assert qdrant_spec["embedding_model"] == "bge-m3:latest"
    assert qdrant_spec["vector_params"]["size"] == 1024
    cypher = (ROOT / "databases/neo4j/schema_constraints.cypher").read_text(encoding="utf-8")
    assert "JPAIS3_LegalDocument" in cypher
    assert "JPAIS3_ResearchFinding" in cypher


def test_bitemporal_never_infers_effective_date() -> None:
    rule = BitemporalRule(
        rule_id="SYN-REG-2026-002",
        publication_date=date(2026, 5, 15),
        promulgation_date=None,
        effective_date=None,
        expiration_date=None,
        recorded_at=date(2026, 12, 21),
    )
    assert rule.is_effective_on(date(2026, 6, 1)) is None
    assert validate_temporal_consistency(rule) == []


def test_bitemporal_valid_and_transaction_time() -> None:
    rule = BitemporalRule(
        rule_id="SYN-REG-2026-001",
        publication_date=date(2026, 3, 10),
        promulgation_date=date(2026, 3, 10),
        effective_date=date(2026, 4, 1),
        expiration_date=date(2027, 3, 31),
        recorded_at=date(2026, 4, 2),
        superseded_at=date(2026, 12, 1),
    )
    assert rule.is_effective_on(date(2026, 3, 31)) is False
    assert rule.is_effective_on(date(2026, 4, 1)) is True
    assert rule.is_effective_on(date(2027, 4, 1)) is False
    assert rule.is_active_record_on(date(2026, 5, 1)) is True
    assert rule.is_active_record_on(date(2026, 12, 1)) is False
    assert validate_temporal_consistency(rule) == []


def test_bitemporal_detects_invalid_bounds() -> None:
    bad = BitemporalRule(
        rule_id="BAD-1",
        publication_date=date(2026, 1, 1),
        promulgation_date=None,
        effective_date=date(2026, 6, 1),
        expiration_date=date(2026, 5, 1),
        recorded_at=date(2026, 6, 10),
        superseded_at=date(2026, 6, 1),
    )
    errs = validate_temporal_consistency(bad)
    assert len(errs) == 2
