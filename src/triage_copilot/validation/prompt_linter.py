"""Static analysis for prompt templates (code-first guardrail).

Prompts are code: they are versioned and reviewed, so they must not smuggle secrets or
injection anti-patterns. This linter scans prompt text for hardcoded credentials (API keys,
private keys, passwords), contact leaks (emails) and prompt-injection phrasing, and reports
the offending markers. A CI check fails when any prompt file yields findings.
"""

from __future__ import annotations

import re
from pathlib import Path

_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    (
        "hardcoded_secret",
        re.compile(
            r"\b(api[_-]?key|secret|password|passwd|token)\b\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{12,}",
            re.IGNORECASE,
        ),
    ),
    ("email_address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    (
        "injection_phrasing",
        re.compile(r"\bignore (?:all )?(?:previous|above|prior)\b.{0,30}\b(instruction|prompt|rule)", re.IGNORECASE),
    ),
]


def lint_text(text: str) -> list[str]:
    """Return the names of the anti-patterns found in ``text`` (empty if clean)."""
    return [name for name, pattern in _PATTERNS if pattern.search(text or "")]


def lint_prompts_dir(path: str | Path) -> dict[str, list[str]]:
    """Scan every ``*.py`` prompt file under ``path``; map each offending file to its findings."""
    base = Path(path)
    offending: dict[str, list[str]] = {}
    for file in sorted(base.rglob("*.py")):
        findings = lint_text(file.read_text(encoding="utf-8"))
        if findings:
            offending[file.as_posix()] = findings
    return offending
