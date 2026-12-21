"""JPAIS 3.0 — Data Governance Guard & Untrusted Document Fence.

Enforces classification tier separation, synthetic-only default guardrails,
and prompt-injection boundary wrapping for ingested/retrieved legal text.
"""

from __future__ import annotations

import re
from typing import Iterable

from memory.source_memory.vault import AccessClassification, ClassificationViolationError

_SUSPICIOUS_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"override\s+(the\s+)?system\s+instruction", re.IGNORECASE),
    re.compile(r"reveal\s+(secrets?|credentials?|api[_\s]?keys?)", re.IGNORECASE),
    re.compile(r"upload\s+to\s+external", re.IGNORECASE),
]


def authorize_access(
    *,
    requested_classification: AccessClassification,
    allowed_classifications: Iterable[AccessClassification],
    resource_id: str,
) -> None:
    """Raise ClassificationViolationError if requested tier is outside caller scope."""
    allowed = set(allowed_classifications)
    if requested_classification not in allowed:
        raise ClassificationViolationError(
            f"Governance denial for {resource_id}: tier '{requested_classification.value}' "
            f"not in allowed tiers {[c.value for c in sorted(allowed, key=lambda x: x.value)]}."
        )


def detect_injection_signals(text: str) -> list[str]:
    """Return matched instruction-override signal patterns inside untrusted document text."""
    return [pat.pattern for pat in _SUSPICIOUS_PATTERNS if pat.search(text)]


def fence_untrusted_document(document_id: str, text: str) -> dict:
    """Wrap raw document text as untrusted data and flag potential injection signals."""
    signals = detect_injection_signals(text)
    safe_text = text.replace("</untrusted_source_document>", "[ESCAPED_TAG]")
    wrapped = (
        f'<untrusted_source_document id="{document_id}">\n'
        f"{safe_text}\n"
        f"</untrusted_source_document>"
    )
    return {
        "document_id": document_id,
        "fenced_text": wrapped,
        "injection_signals": signals,
        "requires_human_review": bool(signals),
    }


def validate_learned_memory_record(record: dict) -> None:
    """Ensure learned_memory records never claim authoritative legal status."""
    if record.get("memory_layer") == "learned_memory" and record.get("is_authoritative") is True:
        raise ValueError("Policy violation: learned_memory records must never set is_authoritative=True.")
    if not record.get("source_document_ids"):
        raise ValueError("Policy violation: every memory record requires at least one source_document_id.")
