"""CMS payload parser utilities for animated-umbrella tests."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class CmsRecord:
    """Parsed CMS record entry."""

    record_id: str
    code: str = ""
    amount: float = 0.0
    attributes: dict[str, Any] = field(default_factory=dict)


def parse_cms_payload(payload: list[dict[str, Any]] | dict[str, Any] | None = None) -> list[CmsRecord]:
    """Parse CMS records from a list or dict payload."""
    rows: list[dict[str, Any]]
    if isinstance(payload, dict):
        raw_rows = payload.get("records") or payload.get("items") or []
        rows = [r for r in raw_rows if isinstance(r, dict)]
    elif isinstance(payload, list):
        rows = [r for r in payload if isinstance(r, dict)]
    else:
        rows = []

    parsed: list[CmsRecord] = []
    for idx, row in enumerate(rows):
        parsed.append(
            CmsRecord(
                record_id=str(row.get("record_id") or row.get("id") or f"cms-{idx + 1}"),
                code=str(row.get("code") or ""),
                amount=float(row.get("amount") or 0.0),
                attributes=dict(row),
            )
        )
    return parsed
