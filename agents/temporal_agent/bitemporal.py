"""JPAIS 3.0 — Bitemporal Legal Intelligence Module (Milestone 10).

Models VALID TIME (when a legal rule applies) independently from
TRANSACTION TIME (when the system recorded or superseded the record).
Never infers effective_date from publication_date without explicit source support.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class BitemporalRule:
    rule_id: str
    publication_date: Optional[date]
    promulgation_date: Optional[date]
    effective_date: Optional[date]  # Valid time start (explicit source support only)
    expiration_date: Optional[date]  # Valid time end (None = open-ended)
    recorded_at: date  # Transaction time start
    superseded_at: Optional[date] = None  # Transaction time end

    def is_effective_on(self, target_date: date) -> Optional[bool]:
        """Return True/False if valid-time bounds are known, else None (never infer from publication_date)."""
        if self.effective_date is None:
            return None
        if target_date < self.effective_date:
            return False
        if self.expiration_date is not None and target_date > self.expiration_date:
            return False
        return True

    def is_active_record_on(self, as_of_tx_date: date) -> bool:
        """Return True if this record version was active in transaction time on as_of_tx_date."""
        if as_of_tx_date < self.recorded_at:
            return False
        if self.superseded_at is not None and as_of_tx_date >= self.superseded_at:
            return False
        return True


def validate_temporal_consistency(rule: BitemporalRule) -> list[str]:
    """Return list of temporal consistency violations (empty list = valid)."""
    errors: list[str] = []
    if rule.effective_date and rule.expiration_date and rule.expiration_date < rule.effective_date:
        errors.append("expiration_date cannot precede effective_date.")
    if rule.superseded_at and rule.superseded_at < rule.recorded_at:
        errors.append("superseded_at cannot precede recorded_at.")
    return errors
