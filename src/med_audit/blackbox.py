"""Forensic document parser and timeline reconstruction helpers for blackbox tests."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ForensicDocument:
    """Normalized representation of an ingested forensic document."""

    doc_id: str
    source: str = "unknown"
    timestamp: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    raw_text: str = ""


@dataclass
class TimelineEvent:
    """Chronological event derived from parsed forensic documents."""

    sequence: int
    timestamp: str
    doc_id: str
    event_type: str
    summary: str
    details: dict[str, Any] = field(default_factory=dict)


def parse_forensic_documents(documents: list[dict[str, Any] | str] | None = None) -> list[ForensicDocument]:
    """Parse raw forensic document dictionaries or strings into structured records."""
    parsed: list[ForensicDocument] = []
    for idx, item in enumerate(documents or []):
        if isinstance(item, str):
            parsed.append(
                ForensicDocument(
                    doc_id=f"doc-{idx + 1}",
                    source="text",
                    timestamp=None,
                    metadata={"index": idx},
                    raw_text=item,
                )
            )
        elif isinstance(item, dict):
            doc_id = str(item.get("doc_id") or item.get("id") or f"doc-{idx + 1}")
            source = str(item.get("source") or item.get("kind") or "document")
            ts = item.get("timestamp") or item.get("date")
            raw_text = str(item.get("text") or item.get("content") or "")
            meta = {k: v for k, v in item.items() if k not in {"doc_id", "id", "source", "kind", "timestamp", "date", "text", "content"}}
            parsed.append(
                ForensicDocument(
                    doc_id=doc_id,
                    source=source,
                    timestamp=str(ts) if ts is not None else None,
                    metadata=meta,
                    raw_text=raw_text,
                )
            )
    return parsed


def reconstruct_timeline(documents: list[ForensicDocument | dict[str, Any] | str] | None = None) -> list[TimelineEvent]:
    """Build an ordered timeline of events from parsed or raw forensic documents."""
    normalized: list[ForensicDocument] = []
    for item in documents or []:
        if isinstance(item, ForensicDocument):
            normalized.append(item)
        else:
            normalized.extend(parse_forensic_documents([item]))

    sorted_docs = sorted(
        normalized,
        key=lambda d: (d.timestamp is None, d.timestamp or "", d.doc_id),
    )
    events: list[TimelineEvent] = []
    for seq, doc in enumerate(sorted_docs, start=1):
        events.append(
            TimelineEvent(
                sequence=seq,
                timestamp=doc.timestamp or "1970-01-01T00:00:00Z",
                doc_id=doc.doc_id,
                event_type=f"{doc.source}_recorded",
                summary=doc.raw_text[:120] if doc.raw_text else f"Document {doc.doc_id}",
                details=dict(doc.metadata),
            )
        )
    return events
