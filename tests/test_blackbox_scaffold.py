"""Baseline smoke checks for forensic document parsing and timeline reconstruction."""

from __future__ import annotations

from med_audit.blackbox import parse_forensic_documents, reconstruct_timeline


def test_parse_and_reconstruct_timeline() -> None:
    docs = parse_forensic_documents(
        [
            {"doc_id": "d2", "source": "eob", "timestamp": "2026-02-10T00:00:00Z", "text": "Second event"},
            {"doc_id": "d1", "source": "claim", "timestamp": "2026-01-15T00:00:00Z", "text": "First event"},
        ]
    )
    assert len(docs) == 2
    timeline = reconstruct_timeline(docs)
    assert [ev.doc_id for ev in timeline] == ["d1", "d2"]
    assert [ev.sequence for ev in timeline] == [1, 2]
