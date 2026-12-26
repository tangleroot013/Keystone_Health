"""Top-level med_audit package forwarding submodules to src/med_audit."""

from __future__ import annotations

import importlib
from pathlib import Path

_SRC_MED_AUDIT = Path(__file__).resolve().parent.parent / "src" / "med_audit"
if _SRC_MED_AUDIT.is_dir():
    __path__ = [str(Path(__file__).resolve().parent), str(_SRC_MED_AUDIT)]

from src.med_audit.blackbox import (
    ForensicDocument,
    TimelineEvent,
    parse_forensic_documents,
    reconstruct_timeline,
)

for _sub in ("config_loader", "engine", "models", "rules", "sanitizer", "telemetry", "web"):
    try:
        globals()[_sub] = importlib.import_module(f"src.med_audit.{_sub}")
    except Exception:
        pass

__all__ = [
    "ForensicDocument",
    "TimelineEvent",
    "parse_forensic_documents",
    "reconstruct_timeline",
]
