from __future__ import annotations

import os
from collections.abc import Callable, Iterable
from dataclasses import asdict, is_dataclass
from typing import Any

from src.sol_rule import AuditFinding, BaseAuditRule, FindingSeverity

V2_SEVERITY_MAP: dict[FindingSeverity, str] = {
    FindingSeverity.VIOLATION: "CRITICAL",
    FindingSeverity.WARNING: "HIGH",
    FindingSeverity.INFO: "INFO",
}

SEVERITY_SORT_RANK: dict[FindingSeverity, int] = {
    FindingSeverity.VIOLATION: 0,
    FindingSeverity.WARNING: 1,
    FindingSeverity.INFO: 2,
}


class ConfigValidationError(ValueError):
    """Raised when engine configuration or required runtime secrets are invalid."""


def resolve_hmac_secret(env: dict[str, str] | None = None) -> bytes:
    """Resolve PA_AUDIT_HMAC_SECRET from the environment; fail closed if absent or blank."""
    source = os.environ if env is None else env
    raw_secret = source.get("PA_AUDIT_HMAC_SECRET", "")
    secret = raw_secret.strip()
    if not secret:
        raise ValueError(
            "Missing or empty PA_AUDIT_HMAC_SECRET environment variable; "
            "set PA_AUDIT_HMAC_SECRET in the runtime environment rather than config files."
        )
    return secret.encode("utf-8")


def reject_yaml_secret_key(config_data: dict[str, Any]) -> None:
    """Reject secret_key in YAML config so secrets never enter version-controlled config."""
    audit_engine_cfg = config_data.get("audit_engine")
    if isinstance(audit_engine_cfg, dict) and "secret_key" in audit_engine_cfg:
        raise ConfigValidationError(
            "Inline secret_key in configuration is forbidden; set PA_AUDIT_HMAC_SECRET in the environment."
        )
    if "secret_key" in config_data:
        raise ConfigValidationError(
            "Inline secret_key in configuration is forbidden; set PA_AUDIT_HMAC_SECRET in the environment."
        )


def _finding_to_dict(finding: AuditFinding) -> dict[str, Any]:
    payload = asdict(finding) if is_dataclass(finding) else dict(finding.__dict__)
    severity = finding.severity
    payload["severity_enum"] = severity
    payload["severity"] = severity.value
    payload["v2_severity"] = V2_SEVERITY_MAP.get(severity, severity.value)
    return payload


class ForensicAuditEngine:
    """Evaluates claim records across configured rules and records per-rule execution trails."""

    def __init__(
        self,
        rules: Iterable[BaseAuditRule],
        template_renderers: dict[str, Callable[..., str]] | None = None,
        hmac_secret: bytes | None = None,
        raise_on_rule_error: bool = False,
    ) -> None:
        self.rules: list[BaseAuditRule] = list(rules)
        self.template_renderers: dict[str, Callable[..., str]] = dict(
            template_renderers or {}
        )
        self.hmac_secret: bytes = (
            hmac_secret if hmac_secret is not None else resolve_hmac_secret()
        )
        self.raise_on_rule_error: bool = raise_on_rule_error

    def audit_claim(self, record: Any) -> dict[str, Any]:
        findings_with_enum: list[tuple[FindingSeverity, dict[str, Any]]] = []
        rule_trail: list[dict[str, Any]] = []

        for rule in self.rules:
            rule_id = getattr(rule, "rule_id", rule.__class__.__name__)
            if not getattr(rule, "enabled", True):
                rule_trail.append(
                    {
                        "rule_id": rule_id,
                        "status": "SKIPPED_CONFIGURED_OFF",
                    }
                )
                continue

            try:
                finding = rule.evaluate(record)
            except Exception as exc:
                rule_trail.append(
                    {
                        "rule_id": rule_id,
                        "status": "ERROR",
                        "error_type": type(exc).__name__,
                        "error": str(exc),
                    }
                )
                if self.raise_on_rule_error:
                    raise
                continue

            rule_trail.append(
                {
                    "rule_id": rule_id,
                    "status": "EVALUATED",
                    "matched": finding is not None,
                }
            )
            if finding is not None:
                findings_with_enum.append((finding.severity, _finding_to_dict(finding)))

        findings_with_enum.sort(key=lambda item: SEVERITY_SORT_RANK.get(item[0], 99))
        sorted_findings = [entry for _, entry in findings_with_enum]

        return {
            "findings": sorted_findings,
            "rule_trail": rule_trail,
        }


class TemplateNotFoundError(KeyError):
    """Raised when a finding references an unregistered template ID and strict lookup is requested."""


def _normalize_finding_dict(finding: AuditFinding | dict[str, Any]) -> dict[str, Any]:
    if isinstance(finding, dict):
        payload = dict(finding)
        severity_val = payload.get("severity")
        if isinstance(severity_val, FindingSeverity):
            payload["severity_enum"] = severity_val
            payload["severity"] = severity_val.value
            payload.setdefault(
                "v2_severity", V2_SEVERITY_MAP.get(severity_val, severity_val.value)
            )
        elif isinstance(severity_val, str) and "v2_severity" not in payload:
            matched_enum = next(
                (s for s in FindingSeverity if s.value == severity_val), None
            )
            if matched_enum is not None:
                payload.setdefault("severity_enum", matched_enum)
                payload["v2_severity"] = V2_SEVERITY_MAP.get(matched_enum, severity_val)
        return payload
    return _finding_to_dict(finding)


def _attach_render_finding_method() -> None:
    def render_finding(
        self: ForensicAuditEngine,
        finding: AuditFinding | dict[str, Any],
        record: Any = None,
        *,
        on_missing: str = "raise",
    ) -> str | None:
        normalized = _normalize_finding_dict(finding)
        template_id = normalized.get("recommended_template_id")

        if not template_id:
            if on_missing == "raise":
                raise TemplateNotFoundError(
                    "Finding has no recommended_template_id (None or empty)."
                )
            return None

        renderer = self.template_renderers.get(template_id)
        if renderer is None:
            if on_missing == "raise":
                raise TemplateNotFoundError(
                    f"No template renderer registered for template_id '{template_id}'."
                )
            return None

        return renderer(normalized, record)

    ForensicAuditEngine.render_finding = render_finding  # type: ignore[attr-defined]


_attach_render_finding_method()
