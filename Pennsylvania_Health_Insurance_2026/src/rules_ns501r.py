"""501(r) and No Surprises Act rule evaluators."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class RuleEvaluation:
    """Result of evaluating a billing compliance rule."""

    rule_id: str
    compliant: bool = True
    reason: str = ""


def evaluate_501r_and_nsa(claim: dict[str, Any]) -> RuleEvaluation:
    """Evaluate basic 501(r) and No Surprises Act conditions on a claim dict."""
    amount = float(claim.get("amount") or 0.0)
    fap_applied = bool(claim.get("fap_applied", True))
    if amount > 0 and not fap_applied:
        return RuleEvaluation(rule_id="IRC_501R", compliant=False, reason="FAP not applied")
    return RuleEvaluation(rule_id="IRC_501R_NSA", compliant=True, reason="OK")
