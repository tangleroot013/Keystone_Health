"""Explanation of Benefits (EOB) reconciliation helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ReconciliationResult:
    """Outcome of reconciling a bill against an EOB."""

    claim_id: str
    billed_amount: float
    plan_paid: float
    patient_responsibility: float
    matched: bool = True


def reconcile_eob(claim: dict[str, Any], eob: dict[str, Any] | None = None) -> ReconciliationResult:
    """Reconcile billed amount against EOB payment and patient responsibility."""
    eob_data = eob or {}
    billed = float(claim.get("billed_amount") or claim.get("amount") or 0.0)
    paid = float(eob_data.get("plan_paid") or 0.0)
    patient = float(eob_data.get("patient_responsibility") or max(0.0, billed - paid))
    return ReconciliationResult(
        claim_id=str(claim.get("claim_id") or claim.get("id") or "claim-1"),
        billed_amount=billed,
        plan_paid=paid,
        patient_responsibility=patient,
        matched=abs((paid + patient) - billed) < 0.01,
    )
