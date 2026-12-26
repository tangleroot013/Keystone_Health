"""Audit pipeline engine helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class EngineReport:
    """Summary report emitted by the audit engine."""

    processed: int
    violations: list[dict[str, Any]] = field(default_factory=list)


class AuditEngine:
    """Lightweight audit runner for test suites."""

    def run(self, records: list[dict[str, Any]] | None = None) -> EngineReport:
        items = list(records or [])
        return EngineReport(processed=len(items), violations=[])
