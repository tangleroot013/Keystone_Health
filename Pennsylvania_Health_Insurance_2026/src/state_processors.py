"""State-specific claim and debt processors."""

from __future__ import annotations

from typing import Any


def process_state_claim(claim: dict[str, Any], state: str = "PA") -> dict[str, Any]:
    """Return a normalized claim dictionary tagged with state processing metadata."""
    out = dict(claim)
    out["state"] = (state or "PA").upper()
    out["processed"] = True
    return out
