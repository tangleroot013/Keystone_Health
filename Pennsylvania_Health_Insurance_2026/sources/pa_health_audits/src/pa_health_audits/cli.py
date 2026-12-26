"""CLI entry point for pa_health_audits."""

from __future__ import annotations

import argparse
from typing import Sequence

from pa_health_audits.auditor import run_audit


def build_parser() -> argparse.ArgumentParser:
    """Create argument parser for pa_health_audits CLI."""
    parser = argparse.ArgumentParser(prog="pa-health-audits", description="PA Health Audits CLI")
    parser.add_argument("--dry-run", action="store_true", help="Run audit without writing output")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute CLI command and return exit status."""
    parser = build_parser()
    _ = parser.parse_args(list(argv) if argv is not None else [])
    _ = run_audit([])
    return 0
