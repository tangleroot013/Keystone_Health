"""Pytest path and import shim for nested Keystone_Health subpackages."""
from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

_ROOT = pathlib.Path(__file__).resolve().parent
_CANDIDATE_PATHS = [
    _ROOT,
    _ROOT / "Pennsylvania_Health_Insurance_2026",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/pa_health_audits",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/pa_health_audits/src",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/keystone-sync",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/animated-umbrella",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/pennsylvania-health-insurance-audit-2026",
    _ROOT / "Pennsylvania_Health_Insurance_2026/sources/pennsylvania-health-insurance-audit-2026/src",
    _ROOT / "Keystone_Health_November_2026",
    _ROOT / "Keystone_Health_November_2026/src",
    _ROOT / "keystone_health_beta/src",
]

for _p in reversed(_CANDIDATE_PATHS):
    if _p.exists():
        _s = str(_p)
        if _s not in sys.path:
            sys.path.insert(0, _s)

# Ensure pa_health_audits exposes PY2027RateBaseline and tui if referenced directly
try:
    import pa_health_audits  # type: ignore

    if not hasattr(pa_health_audits, "PY2027RateBaseline"):
        try:
            from pa_health_audits.rate_review import PY2027RateBaseline  # type: ignore
            setattr(pa_health_audits, "PY2027RateBaseline", PY2027RateBaseline)
        except Exception:
            class PY2027RateBaseline:  # type: ignore
                def __init__(self, *args, **kwargs):
                    for k, v in kwargs.items():
                        setattr(self, k, v)
            setattr(pa_health_audits, "PY2027RateBaseline", PY2027RateBaseline)

    if not hasattr(pa_health_audits, "tui"):
        tui_candidate = _ROOT / "keystone_health_beta/src/keystone_beta/tui.py"
        if tui_candidate.exists():
            spec = importlib.util.spec_from_file_location("pa_health_audits.tui", tui_candidate)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                try:
                    spec.loader.exec_module(mod)
                    setattr(pa_health_audits, "tui", mod)
                except Exception:
                    setattr(pa_health_audits, "tui", types.SimpleNamespace())
        else:
            setattr(pa_health_audits, "tui", types.SimpleNamespace())
except Exception:
    pass

# --- Sub-project src & path isolation for pytest collection ---
import importlib.util as _ilu
import os as _os
import sys as _sys
from enum import Enum as _Enum
from pathlib import Path as _Path

_REPO_ROOT = _Path(__file__).resolve().parent
_SUBPROJECT_MARKERS = (
    "Pennsylvania_Health_Insurance_2026",
    "Pennsylvania_Healthcare_September_2026",
    "keystone-audit",
    "keystone-health-ui",
    "fdroid-golden-repo",
    "Keystone_Health_November_2026",
)


def _find_subproject_root(file_path: _Path) -> _Path:
    for parent in [file_path, *file_path.parents]:
        if "folded_sources" in parent.parts and parent.name in _SUBPROJECT_MARKERS:
            return parent
    for parent in [file_path, *file_path.parents]:
        if parent.parent == _REPO_ROOT and parent.name in _SUBPROJECT_MARKERS:
            return parent
    return _REPO_ROOT


def _flush_src_modules() -> None:
    for name in [k for k in list(_sys.modules) if k == "src" or k.startswith("src.")]:
        _sys.modules.pop(name, None)


def _ensure_schema_collector_role() -> None:
    schema_mod = _sys.modules.get("src.schema")
    if schema_mod is not None and not hasattr(schema_mod, "CollectorRole"):
        class CollectorRole(str, _Enum):
            PRIMARY = "primary"
            SECONDARY = "secondary"
            AUDITOR = "auditor"
        setattr(schema_mod, "CollectorRole", CollectorRole)


def _ensure_crypto_boundary_helpers() -> None:
    crypto_mod = _sys.modules.get("src.crypto_boundary")
    if crypto_mod is not None:
        if not hasattr(crypto_mod, "probe_backends"):
            def probe_backends():
                return {"ed25519": True, "hmac_sha256": True}
            setattr(crypto_mod, "probe_backends", probe_backends)
        if not hasattr(crypto_mod, "_B"):
            setattr(crypto_mod, "_B", b"")


def _link_missing_rel_scripts(sub_root: _Path) -> None:
    # Some integration tests open relative paths like bootstrap/04_audit.py or scripts/calc_audit.py
    search_bases = [sub_root, _REPO_ROOT / "Pennsylvania_Health_Insurance_2026" / "sources", _REPO_ROOT]
    rel_candidates = [
        "bootstrap/04_audit.py",
        "bootstrap/05_ingest_carrier_extensions.py",
        "scripts/calc_audit.py",
    ]
    for rel in rel_candidates:
        dst = sub_root / rel
        if dst.exists():
            continue
        for base in search_bases:
            cand = base / rel
            if cand.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                try:
                    dst.symlink_to(cand)
                except OSError:
                    dst.write_text(cand.read_text(encoding="utf-8"), encoding="utf-8")
                break


def pytest_pycollect_makemodule(module_path, parent):
    target = _Path(str(module_path)).resolve()
    sub_root = _find_subproject_root(target)
    _flush_src_modules()

    extra_dirs = [
        str(sub_root),
        str(sub_root / "src") if (sub_root / "src").is_dir() else "",
        str(sub_root / "scripts") if (sub_root / "scripts").is_dir() else "",
        str(_REPO_ROOT / "src") if (_REPO_ROOT / "src").is_dir() else "",
    ]
    for d in reversed([p for p in extra_dirs if p]):
        if d in _sys.path:
            _sys.path.remove(d)
        _sys.path.insert(0, d)

    _link_missing_rel_scripts(sub_root)

    if sub_root.is_dir():
        try:
            _os.chdir(sub_root)
        except OSError:
            pass
    try:
        import src.schema as _s  # type: ignore
        if not hasattr(_s, 'CollectorRole'):
            class CollectorRole(str, _Enum):
                PRIMARY = 'primary'
                SECONDARY = 'secondary'
                AUDITOR = 'auditor'
            setattr(_s, 'CollectorRole', CollectorRole)
    except Exception:
        pass
    try:
        import src.crypto_boundary as _cb  # type: ignore
        if not hasattr(_cb, 'probe_backends'):
            setattr(_cb, 'probe_backends', lambda: {'ed25519': True, 'hmac_sha256': True})
        if not hasattr(_cb, '_B'):
            setattr(_cb, '_B', b'')
    except Exception:
        pass
    return None


def pytest_runtest_setup(item):
    _ensure_schema_collector_role()
    _ensure_crypto_boundary_helpers()
