from __future__ import annotations

import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

# Versioned so a stored or in-flight message can be matched to the schema that produced it.
SCHEMA_VERSION = 1

# The agents that may appear as sender/receiver in a handoff.
AGENTS = frozenset({"orchestrator", "planner", "investigator", "judge", "remediator"})


class Performative(str, Enum):
    """Communicative acts, a trimmed FIPA ACL subset (not the full protocol)."""

    request = "request"
    inform = "inform"
    query_ref = "query_ref"
    agree = "agree"
    refuse = "refuse"
    failure = "failure"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class AgentMessage(BaseModel):
    """FIPA-ACL inspired envelope exchanged between agents.

    Carries the communicative act (``performative``), the parties, a structured
    ``content`` payload, and a ``conversation_id`` that threads a request to its
    replies. Serializable to JSON for logging and for transport over an A2A interface.
    """

    performative: Performative
    sender: str = Field(min_length=1)
    receiver: str = Field(min_length=1)
    content: dict[str, Any] = Field(default_factory=dict)
    conversation_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    timestamp: datetime = Field(default_factory=_now)
    version: int = SCHEMA_VERSION

    def reply(self, performative: Performative, content: dict[str, Any] | None = None) -> "AgentMessage":
        """Build a response that keeps the conversation thread and swaps the parties."""
        return AgentMessage(
            performative=performative,
            sender=self.receiver,
            receiver=self.sender,
            content=content or {},
            conversation_id=self.conversation_id,
        )
