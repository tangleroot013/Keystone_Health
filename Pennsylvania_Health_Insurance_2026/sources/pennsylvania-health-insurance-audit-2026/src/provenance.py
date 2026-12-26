"""Provenance tracking utilities for Pennsylvania health insurance audit tests."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ProvenanceRecord:
    """Cryptographic/source provenance entry for an audit artifact."""

    artifact_id: str
    source_uri: str
    sha256: str
    metadata: dict[str, Any] = field(default_factory=dict)


def compute_sha256(content: str | bytes) -> str:
    """Compute hex SHA-256 digest of string or bytes."""
    data = content.encode("utf-8") if isinstance(content, str) else content
    return hashlib.sha256(data).hexdigest()


def record_provenance(artifact_id: str, source_uri: str, content: str | bytes = "") -> ProvenanceRecord:
    """Create a ProvenanceRecord for a given artifact."""
    return ProvenanceRecord(
        artifact_id=artifact_id,
        source_uri=source_uri,
        sha256=compute_sha256(content),
    )
