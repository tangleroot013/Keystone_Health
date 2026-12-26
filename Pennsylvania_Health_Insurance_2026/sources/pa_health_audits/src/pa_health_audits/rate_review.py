"""Rate review baseline models for pa_health_audits."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PY2027RateBaseline:
    """Baseline rate-review parameters for plan year 2027."""

    plan_year: int = 2027
    state: str = "PA"
    trend_factor: float = 1.0
    notes: dict[str, Any] = field(default_factory=dict)
