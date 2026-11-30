from __future__ import annotations

import logging
from typing import Any

from triage_copilot.investigation.messages import AGENTS, AgentMessage, Performative
from triage_copilot.investigation.ports import AuditSink
from triage_copilot.validation.injection_guard import matched_spans

logger = logging.getLogger(__name__)

# Replies an agent may send back to whoever addressed it.
_RESPONSE = frozenset({Performative.inform, Performative.agree, Performative.refuse, Performative.failure})

# Directed channel policy: which performatives are permitted from a sender to a receiver.
# A pair that is absent has no channel at all, so e.g. the investigator cannot address the
# remediator directly (preventing an indirect privilege escalation across roles).
ALLOWED: dict[tuple[str, str], frozenset[Performative]] = {
    ("orchestrator", "planner"): frozenset({Performative.request}),
    ("planner", "orchestrator"): _RESPONSE,
    ("orchestrator", "investigator"): frozenset({Performative.request, Performative.query_ref}),
    ("investigator", "orchestrator"): _RESPONSE,
    ("orchestrator", "judge"): frozenset({Performative.request, Performative.query_ref}),
    ("judge", "orchestrator"): _RESPONSE,
    ("orchestrator", "remediator"): frozenset({Performative.request}),
    ("remediator", "orchestrator"): _RESPONSE,
    # Direct evidence handoff.
    ("investigator", "judge"): frozenset({Performative.inform}),
}

# Only these roles may carry an executable action directive in a message content.
_ACTION_AUTHORIZED = frozenset({"remediator", "orchestrator"})
_ACTION_KEYS = ("action", "actions", "tool", "tool_call", "command", "execute")


class CommunicationError(ValueError):
    """Raised when an inter-agent message violates the communication policy."""


def _embedded_injection(content: dict[str, Any]) -> list[str]:
    spans: list[str] = []
    for value in content.values():
        if isinstance(value, str):
            spans.extend(matched_spans(value))
    return spans


def violation(message: AgentMessage) -> str | None:
    """Return the reason a message is rejected, or ``None`` when it is well-formed."""
    if message.sender not in AGENTS:
        return f"unknown sender: {message.sender}"
    if message.receiver not in AGENTS:
        return f"unknown receiver: {message.receiver}"
    if message.sender == message.receiver:
        return "self-addressed message"
    allowed = ALLOWED.get((message.sender, message.receiver))
    if allowed is None:
        return f"no channel from {message.sender} to {message.receiver}"
    if message.performative not in allowed:
        return f"performative '{message.performative.value}' not permitted from {message.sender} to {message.receiver}"
    if message.sender not in _ACTION_AUTHORIZED and any(key in message.content for key in _ACTION_KEYS):
        return f"role escalation: {message.sender} may not issue executable directives"
    spans = _embedded_injection(message.content)
    if spans:
        return "embedded injection directive: " + " | ".join(spans[:3])
    return None


def guard_message(message: AgentMessage, audit: AuditSink, execution_id: str) -> AgentMessage:
    """Validate an inter-agent message; audit and reject anything malformed or unsafe."""
    reason = violation(message)
    if reason is not None:
        logger.warning(
            "[%s] inter-agent message rejected (%s -> %s, %s): %s",
            execution_id,
            message.sender,
            message.receiver,
            message.performative.value,
            reason,
        )
        audit.log(
            execution_id,
            "inter_agent_message_rejected",
            sender=message.sender,
            receiver=message.receiver,
            performative=message.performative.value,
            conversation_id=message.conversation_id,
            reason=reason,
        )
        raise CommunicationError(reason)
    return message
