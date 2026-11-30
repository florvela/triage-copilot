from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from triage_copilot.investigation.comm_guard import CommunicationError, guard_message
from triage_copilot.investigation.messages import AgentMessage
from triage_copilot.investigation.ports import AuditSink

# A handler is an agent's local entry point: it consumes an AgentMessage and returns one.
# The same signature maps onto an A2A transport (JSON-RPC/REST) without touching the core.
AgentHandler = Callable[[AgentMessage], AgentMessage]

_JSON = ["application/json"]

# Agent Cards (A2A discovery): identity, local endpoint, auth and skills per agent. Local
# transport carries no API keys. Endpoints are placeholders a real deployment would swap
# for HTTP URLs.
AGENT_CARDS: dict[str, dict] = {
    "planner": {
        "name": "planner",
        "description": "Decomposes a SIEM alert into retrieval and remediation subquestions.",
        "endpoint": "local://planner",
        "auth": {"schemes": []},
        "skills": [
            {"id": "plan", "description": "Produce focused retrieval queries from an alert",
             "input_modes": _JSON, "output_modes": _JSON},
        ],
    },
    "investigator": {
        "name": "investigator",
        "description": "Retrieves and screens evidence from the hybrid RAG corpus.",
        "endpoint": "local://investigator",
        "auth": {"schemes": []},
        "skills": [
            {"id": "investigate", "description": "Gather evidence for a subquestion",
             "input_modes": _JSON, "output_modes": _JSON},
        ],
    },
    "judge": {
        "name": "judge",
        "description": "Checks grounding and classifies the alert against the rubric.",
        "endpoint": "local://judge",
        "auth": {"schemes": []},
        "skills": [
            {"id": "classify", "description": "Score evidence and propose a triage decision",
             "input_modes": _JSON, "output_modes": _JSON},
        ],
    },
    "remediator": {
        "name": "remediator",
        "description": "Proposes a response plan from the investigation report.",
        "endpoint": "local://remediator",
        "auth": {"schemes": []},
        "skills": [
            {"id": "propose", "description": "Select response actions from available tools",
             "input_modes": _JSON, "output_modes": _JSON},
        ],
    },
}


def agent_card(name: str) -> dict:
    card = AGENT_CARDS.get(name)
    if card is None:
        raise KeyError(name)
    return card


@dataclass
class A2ARouter:
    """Single interface for agent handoffs, decoupled from direct in-process calls.

    Every message is validated by the communication guard before it reaches the
    destination agent, so the same routing works whether the handler is local or
    exposed over an A2A transport.
    """

    audit: AuditSink
    _handlers: dict[str, AgentHandler] = field(default_factory=dict)

    def register(self, agent: str, handler: AgentHandler) -> None:
        self._handlers[agent] = handler

    def dispatch(self, message: AgentMessage, execution_id: str = "a2a") -> AgentMessage:
        guard_message(message, self.audit, execution_id)
        handler = self._handlers.get(message.receiver)
        if handler is None:
            raise CommunicationError(f"no agent registered for {message.receiver}")
        return handler(message)
