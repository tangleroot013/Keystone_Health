"""Textual/terminal UI helpers for pa_health_audits."""

from __future__ import annotations

from typing import Any


def format_audit_banner(title: str = "PA Health Audit", status: str = "READY") -> str:
    """Format a compact status banner for TUI tests."""
    return f"[{status}] {title}"


def build_menu_items() -> list[dict[str, Any]]:
    """Return default TUI navigation items."""
    return [
        {"id": "auditor", "label": "Run Claim Auditor"},
        {"id": "rates", "label": "PY2027 Rate Baseline"},
        {"id": "export", "label": "Export Audit Packet"},
    ]
