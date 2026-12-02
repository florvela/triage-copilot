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
    # Leftover development markers that should never ship in a reviewed prompt.
    ("todo_marker", re.compile(r"\b(?:TODO|FIXME|XXX|HACK)\b")),
    # Obvious credential placeholders that signal a prompt was meant to be filled in.
    (
        "placeholder_secret",
        re.compile(r"\b(?:your[_-]?(?:api[_-]?key|token|secret)|changeme|replace[_-]?me|xxxx+)\b", re.IGNORECASE),
    ),
]


def lint_text(text: str) -> list[str]:
    """Return the names of the anti-patterns found in ``text`` (empty if clean)."""
    findings = [name for name, pattern in _PATTERNS if pattern.search(text or "")]
    if _has_duplicate_lines(text or ""):
        findings.append("redundant_lines")
    return findings


def _has_duplicate_lines(text: str, min_len: int = 24) -> bool:
    """Flag a prompt that repeats a substantial instruction line verbatim (redundancy)."""
    seen: set[str] = set()
    for raw in text.splitlines():
        line = raw.strip()
        if len(line) < min_len or line.startswith(("#", '"', "'")):
            continue
        if line in seen:
            return True
        seen.add(line)
    return False


def lint_prompts_dir(path: str | Path) -> dict[str, list[str]]:
    """Scan every ``*.py`` prompt file under ``path``; map each offending file to its findings."""
    base = Path(path)
    offending: dict[str, list[str]] = {}
    for file in sorted(base.rglob("*.py")):
        findings = lint_text(file.read_text(encoding="utf-8"))
        if findings:
            offending[file.as_posix()] = findings
    return offending


def main() -> None:
    """CLI gate: scan a prompts directory and exit non-zero on any finding (for CI)."""
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "src/triage_copilot/prompts"
    offending = lint_prompts_dir(target)
    if offending:
        print(f"prompt lint failed ({len(offending)} file(s)):", file=sys.stderr)
        for file, findings in offending.items():
            print(f"  {file}: {', '.join(findings)}", file=sys.stderr)
        sys.exit(1)
    print(f"prompt lint clean: {target}")


if __name__ == "__main__":
    main()
