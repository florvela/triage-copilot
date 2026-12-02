"""PII anonymization and minimization for the LLM boundary (LLM02).

Sensitive-information disclosure is OWASP LLM02. SIEM alerts, the ``matched_event`` and the
retrieved corpus carry identifiers (users, IPs, hosts, principals, accounts, secrets) that
should not reach the generative LLM in the clear. This module pseudonymizes those values
behind stable reference tokens (``<USER_1>``, ``<IP_1>`` ...), keeping the real value in a
protected in-memory vault the LLM never sees. Response actions then operate on the tokens;
the real value is resolved only at the action boundary (see ``PiiVault.resolve_args``),
which mirrors the class pattern of a separate protected store with a reconstruction step.

It also offers field minimization (drop empty/placeholder fields) and a triangulation-risk
estimate, to reduce re-identification by cross-linking several quasi-identifiers.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

# Regex-detectable PII/secrets, matched on string values. Order matters: specific secret
# shapes before the generic ones so a key is not split by the IP/email patterns.
_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("SECRET", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("SECRET", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SECRET", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{20,}")),
    ("ARN", re.compile(r"\barn:aws:[A-Za-z0-9:_\-/.]+")),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    ("MAC", re.compile(r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b")),
    ("IP", re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")),
    ("IP", re.compile(r"\b(?:[0-9A-Fa-f]{1,4}:){2,7}[0-9A-Fa-f]{1,4}\b")),
)

# Key-name -> token kind for identifiers a regex cannot spot (free-form names). Matched as a
# substring of the lowercased key; kept narrow so semantic fields (activity_name, rule_name,
# category_name, log_group_name) are NOT pseudonymized.
_SENSITIVE_KEYS: tuple[tuple[str, str], ...] = (
    ("user_name", "USER"),
    ("username", "USER"),
    ("actor_user", "USER"),
    ("principal", "PRINCIPAL"),
    ("account_id", "ACCOUNT"),
    ("account_uid", "ACCOUNT"),
    ("hostname", "HOST"),
    ("host_id", "HOST"),
    ("access_token", "SECRET"),
    ("session_token", "SECRET"),
    ("email", "EMAIL"),
)

_PLACEHOLDERS = frozenset({"", "-", "null", "none", "n/a"})
_TOKEN_RE = re.compile(r"<[A-Z]+_\d+>")


def _is_placeholder(value: str) -> bool:
    return value.strip().lower() in _PLACEHOLDERS


@dataclass
class PiiVault:
    """Protected store mapping real identifiers to stable reference tokens and back."""

    _to_token: dict[str, str] = field(default_factory=dict)
    _to_real: dict[str, str] = field(default_factory=dict)
    _counts: dict[str, int] = field(default_factory=dict)

    def _token_for(self, kind: str, real: str) -> str:
        if real in self._to_token:
            return self._to_token[real]
        self._counts[kind] = self._counts.get(kind, 0) + 1
        token = f"<{kind}_{self._counts[kind]}>"
        self._to_token[real] = token
        self._to_real[token] = real
        return token

    def mask_text(self, text: str) -> str:
        if not text:
            return text
        masked = text
        for kind, pattern in _PATTERNS:
            masked = pattern.sub(lambda m, k=kind: self._token_for(k, m.group(0)), masked)
        return masked

    def _mask_value(self, key: str, value):
        if isinstance(value, dict):
            return self.mask_event(value)
        if isinstance(value, list):
            return [self._mask_value(key, v) for v in value]
        if not isinstance(value, str) or _is_placeholder(value):
            return value
        lowered = key.lower()
        for needle, kind in _SENSITIVE_KEYS:
            if needle in lowered:
                return self._token_for(kind, value)
        return self.mask_text(value)

    def mask_event(self, event: dict) -> dict:
        """Recursively pseudonymize identifiers in a SIEM event (keys drive name-based masking)."""
        return {key: self._mask_value(key, value) for key, value in event.items()}

    def resolve(self, token: str) -> str:
        return self._to_real.get(token, token)

    def _resolve_value(self, value):
        if isinstance(value, str):
            return _TOKEN_RE.sub(lambda m: self._to_real.get(m.group(0), m.group(0)), value)
        return value

    def resolve_args(self, args: dict) -> dict:
        """Reconstruct the real identifiers in action arguments (action-boundary only)."""
        return {key: self._resolve_value(value) for key, value in args.items()}

    def categories(self) -> list[str]:
        return sorted({token.strip("<>").rsplit("_", 1)[0] for token in self._to_real})

    @property
    def count(self) -> int:
        return len(self._to_real)


def minimize_event(event: dict) -> dict:
    """Drop empty/placeholder fields to reduce the quasi-identifiers available for triangulation."""
    minimized: dict = {}
    for key, value in event.items():
        if isinstance(value, dict):
            inner = minimize_event(value)
            if inner:
                minimized[key] = inner
        elif isinstance(value, str):
            if not _is_placeholder(value):
                minimized[key] = value
        elif value is not None:
            minimized[key] = value
    return minimized


_QUASI_IDENTIFIERS = ("user", "principal", "host", "ip", "account", "email", "time")


def triangulation_risk(event: dict) -> dict:
    """Estimate re-identification risk from how many distinct quasi-identifiers co-occur."""
    present = set()
    for key, value in event.items():
        if isinstance(value, str) and _is_placeholder(value):
            continue
        lowered = key.lower()
        for dim in _QUASI_IDENTIFIERS:
            if dim in lowered:
                present.add(dim)
    dimensions = len(present)
    level = "low" if dimensions <= 1 else "medium" if dimensions <= 3 else "high"
    return {"dimensions": dimensions, "quasi_identifiers": sorted(present), "level": level}


def anonymize_alert(alert: dict, vault: PiiVault, minimize: bool = False) -> dict:
    """Return an alert view safe for the LLM: PII pseudonymized, optionally minimized."""
    anon = dict(alert)
    event = alert.get("matched_event", {})
    if isinstance(event, dict):
        reduced = minimize_event(event) if minimize else event
        anon["matched_event"] = vault.mask_event(reduced)
    for key in ("description", "resolution"):
        if isinstance(alert.get(key), str):
            anon[key] = vault.mask_text(alert[key])
    return anon
