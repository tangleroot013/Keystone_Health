"""Sync dashboard helpers for keystone-sync tests."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class DashboardSummary:
    """Summary state for repository synchronization dashboards."""

    synced_repos: int
    pending_repos: int
    healthy: bool = True


def build_dashboard_state(repos: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Build a serializable dashboard state dictionary from repository status records."""
    items = list(repos or [])
    synced = sum(1 for r in items if r.get("synced", True))
    pending = max(0, len(items) - synced)
    return {
        "synced_repos": synced,
        "pending_repos": pending,
        "total_repos": len(items),
        "healthy": pending == 0,
        "repos": items,
    }


def render_dashboard_text(state: dict[str, Any] | None = None) -> str:
    """Render a plain-text dashboard report."""
    st = state or build_dashboard_state([])
    return (
        f"Keystone Sync Dashboard: healthy={st.get('healthy', True)} "
        f"({st.get('synced_repos', 0)}/{st.get('total_repos', 0)} synced)"
    )
