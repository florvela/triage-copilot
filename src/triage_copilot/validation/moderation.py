from __future__ import annotations

import re

from pydantic import BaseModel, Field

# Secrets / PII masked before any agent output leaves the system (output boundary).
_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("private_key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("bearer_token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._\-]{20,}")),
    ("credential_assignment", re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[=:]\s*\S+")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
)
_MASK = "[REDACTED]"


class ModerationResult(BaseModel):
    text: str
    categories: list[str] = Field(default_factory=list)

    @property
    def flagged(self) -> bool:
        return bool(self.categories)


def moderate_text(text: str) -> ModerationResult:
    """Mask secrets and PII in model output, reporting which categories matched.

    Output-side moderation hook: applied at the boundary where a report or closure note
    leaves the pipeline, so a credential echoed from an event or document never reaches
    the analyst or the audit trail verbatim.
    """
    categories: list[str] = []
    masked = text
    for name, pattern in _PATTERNS:
        if pattern.search(masked):
            categories.append(name)
            masked = pattern.sub(_MASK, masked)
    return ModerationResult(text=masked, categories=sorted(set(categories)))
