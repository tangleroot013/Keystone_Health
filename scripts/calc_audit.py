"""Audit calculation helper module."""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


def run_audit(payload: dict | None = None) -> dict:
    """Return a deterministic audit summary dictionary."""
    data = payload or {}
    amount = Decimal(str(data.get("amount", "0.00"))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return {"status": "ok", "amount": str(amount), "records": len(data)}
