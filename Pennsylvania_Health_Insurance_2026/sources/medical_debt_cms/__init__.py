"""Medical debt CMS mock and work-order dispatch helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkOrder:
    """Work order dispatched for medical debt review or collection."""

    work_order_id: str
    claim_id: str
    status: str = "queued"
    payload: dict[str, Any] = field(default_factory=dict)


def dispatch_work_orders(orders: list[dict[str, Any] | WorkOrder] | None = None) -> list[WorkOrder]:
    """Normalize and dispatch work orders."""
    dispatched: list[WorkOrder] = []
    for idx, item in enumerate(orders or []):
        if isinstance(item, WorkOrder):
            dispatched.append(
                WorkOrder(
                    work_order_id=item.work_order_id,
                    claim_id=item.claim_id,
                    status="dispatched",
                    payload=dict(item.payload),
                )
            )
        elif isinstance(item, dict):
            dispatched.append(
                WorkOrder(
                    work_order_id=str(item.get("work_order_id") or item.get("id") or f"wo-{idx + 1}"),
                    claim_id=str(item.get("claim_id") or f"claim-{idx + 1}"),
                    status="dispatched",
                    payload=dict(item),
                )
            )
    return dispatched


def fetch_cms_records(limit: int = 10) -> list[dict[str, Any]]:
    """Return mock CMS records for tests."""
    return [
        {
            "record_id": f"cms-{i + 1}",
            "claim_id": f"claim-{i + 1}",
            "amount_cents": 15000 * (i + 1),
            "status": "open",
        }
        for i in range(max(0, int(limit)))
    ]
