"""Statute of limitations (SOL) rule evaluation helpers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SolEvaluation:
    """Statute of limitations check result."""

    state: str
    years_limit: int
    expired: bool = False


def evaluate_sol(state: str = "PA", years_elapsed: float = 0.0, years_limit: int = 4) -> SolEvaluation:
    """Evaluate whether a claim exceeds the applicable statute of limitations."""
    norm_state = (state or "PA").upper()
    return SolEvaluation(
        state=norm_state,
        years_limit=years_limit,
        expired=years_elapsed > years_limit,
    )
