"""Top-level med_audit package facade re-exporting blackbox utilities."""

from __future__ import annotations

from src.med_audit.blackbox import (
    ForensicDocument,
    TimelineEvent,
    parse_forensic_documents,
    reconstruct_timeline,
)

__all__ = [
    "ForensicDocument",
    "TimelineEvent",
    "parse_forensic_documents",
    "reconstruct_timeline",
]
