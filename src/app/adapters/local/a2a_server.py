"""Local A2A adapter: a JSON-RPC 2.0 front end over the in-process agent router.

Accepts a serialized ``AgentMessage`` and routes it to the destination agent, or serves
Agent Card discovery. In-process and keyless; a distributed deployment would swap this for
an HTTP endpoint without changing the router or the agents.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from triage_copilot.investigation.a2a import AGENT_CARDS, A2ARouter, agent_card
from triage_copilot.investigation.comm_guard import CommunicationError
from triage_copilot.investigation.messages import AgentMessage

# JSON-RPC error codes (reserved range plus one application code).
_INVALID_REQUEST = -32600
_METHOD_NOT_FOUND = -32601
_INVALID_PARAMS = -32602
_COMMUNICATION_REFUSED = -32001


class JsonRpcA2AServer:
    def __init__(self, router: A2ARouter) -> None:
        self._router = router

    def handle(self, request: dict[str, Any]) -> dict[str, Any]:
        request_id = request.get("id")
        if request.get("jsonrpc") != "2.0" or "method" not in request:
            return _error(request_id, _INVALID_REQUEST, "invalid JSON-RPC request")
        method = request["method"]
        params = request.get("params") or {}

        if method == "message/send":
            return self._message_send(request_id, params)
        if method == "agent/cards":
            return _ok(request_id, {"agents": list(AGENT_CARDS.values())})
        if method == "agent/card":
            try:
                return _ok(request_id, agent_card(str(params.get("name", ""))))
            except KeyError:
                return _error(request_id, _INVALID_PARAMS, "unknown agent")
        return _error(request_id, _METHOD_NOT_FOUND, f"unknown method: {method}")

    def _message_send(self, request_id: Any, params: dict[str, Any]) -> dict[str, Any]:
        try:
            message = AgentMessage.model_validate(params)
        except ValidationError as exc:
            return _error(request_id, _INVALID_PARAMS, f"malformed AgentMessage: {exc.error_count()} errors")
        try:
            response = self._router.dispatch(message, execution_id=message.conversation_id)
        except CommunicationError as exc:
            return _error(request_id, _COMMUNICATION_REFUSED, str(exc))
        return _ok(request_id, response.model_dump(mode="json"))


def _ok(request_id: Any, result: Any) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "result": result}


def _error(request_id: Any, code: int, message: str) -> dict[str, Any]:
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}
