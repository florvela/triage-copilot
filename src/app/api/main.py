from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import ValidationError

from triage_copilot.llm.client import build_llm
from triage_copilot.investigation.orchestrator import investigate_alert
from app.config import get_settings
from triage_copilot.validation.injection_guard import InjectionGuard
from triage_copilot.validation.input_validation import validate_alert
from triage_copilot.rag.indexing import build_reranker
from app.adapters.local.corpus_loader import load_graph, load_store
from app.adapters.local.mock_tools import build_default_registry
from app.adapters.local.tool_access import configured_remediation_role, filter_registry_for_role
from app.adapters.local.audit import AuditLog
from app.adapters.local.mlflow_tracer import build_span_provider
from app.adapters.local.otel_tracer import build_otel_provider
from app.api.rate_limit import install_rate_limit
from triage_copilot.observability import register_provider

import os

_state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    # Trace each investigation per agent: MLflow spans (on by default) and OpenTelemetry
    # (opt-in). Both are optional and degrade to a no-op when their package is absent.
    register_provider(build_span_provider(enabled=os.getenv("MLFLOW_TRACING", "1") != "0"))
    register_provider(
        build_otel_provider(enabled=os.getenv("OTEL_TRACING", "0") not in ("0", "", "false", "False"))
    )
    _state["settings"] = settings
    _state["store"] = load_store(settings)
    _state["reranker"] = build_reranker(settings)
    _state["graph"] = load_graph() if settings.pipeline.graph.retrieval_enabled else None
    _state["llm"] = build_llm(settings)
    _state["guard"] = InjectionGuard(threshold=settings.pipeline.injection_guard.threshold)
    _state["audit"] = AuditLog(settings.log_dir)
    _state["mcp_bridge"] = None
    if os.getenv("REMEDIATION_VIA_MCP", "0") not in ("0", "", "false", "False"):
        from app.adapters.local.mcp_client_tools import build_mcp_registry

        _state["tools"], _state["mcp_bridge"] = build_mcp_registry()
    else:
        _state["tools"] = filter_registry_for_role(
            build_default_registry(), configured_remediation_role()
        )
    yield
    if _state.get("mcp_bridge") is not None:
        _state["mcp_bridge"].stop()
    _state.clear()


app = FastAPI(title="triage-copilot", lifespan=lifespan)
# Cap requests per client over a sliding window (LLM06). Permissive by default.
install_rate_limit(app)


def _dependency_status(state: dict) -> dict[str, bool]:
    """Readiness of each critical dependency, loaded once at startup (warm).

    The model, indices and tools are loaded in ``lifespan`` and reused across requests
    (never per request), so ``/health`` can confirm each is present before serving.
    """
    store = state.get("store")
    return {
        "index": bool(store and getattr(store, "chunks", None)),
        "reranker": state.get("reranker") is not None,
        "llm": state.get("llm") is not None,
        "guard": state.get("guard") is not None,
        "tools": state.get("tools") is not None,
    }


@app.get("/health")
def health() -> dict:
    deps = _dependency_status(_state)
    store = _state.get("store")
    ready = all(deps.values())
    body = {
        "status": "ok" if ready else "unavailable",
        "dependencies": deps,
        "chunks": len(store.chunks) if store else 0,
    }
    if not ready:
        raise HTTPException(status_code=503, detail=body)
    return body


@app.post("/investigate")
def investigate(payload: dict) -> dict:
    try:
        alert = validate_alert(payload).model_dump()
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=[{"loc": e["loc"], "msg": e["msg"]} for e in exc.errors()],
        )

    # No approver over HTTP: destructive actions come back as pending_approval
    # instead of being executed autonomously.
    result = investigate_alert(
        alert,
        _state["store"],
        _state["reranker"],
        _state["llm"],
        _state["settings"].pipeline,
        _state["guard"],
        _state["audit"],
        tools=_state["tools"],
        graph=_state["graph"],
    )
    return {
        "report": result.report,
        "grounded": result.grounded,
        "grounded_reason": result.grounded_reason,
        "citations": result.citations,
        "iterations": result.iterations,
        "used_retrieval": result.used_retrieval,
        "flagged_chunks": result.flagged_chunks,
        "execution_id": result.execution_id,
        "closure": result.closure,
        "actions": [
            {
                "tool": a.tool,
                "args": a.args,
                "destructive": a.destructive,
                "status": a.status,
                "reason": a.reason,
                "result": a.result,
            }
            for a in result.actions
        ],
    }
