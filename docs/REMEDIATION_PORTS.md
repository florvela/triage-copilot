# Remediation capabilities as transport-agnostic ports

Agents are, at bottom, software consuming APIs, and they are agnostic to the medium (REST, gRPC,
a database, a message bus). This copilot keeps that separation with the hexagonal architecture: the
library defines the **capability contract** and the app layer supplies an interchangeable **adapter**.

## The port

A remediation capability is a `Tool` (`investigation/tools.py`): `name`, `description`,
`parameters` (JSON schema), a `destructive` flag, and a `run(args) -> dict` callable. The
`ToolRegistry` is the port the Remediator and the approval gate depend on — neither knows how a
tool reaches the real world.

## Capability contracts

Each capability has a fixed input/output contract, independent of transport:

| Capability | Input (args) | Output | Destructive |
| --- | --- | --- | --- |
| `disable_credential` | `principal`, `credential_id` | `{status, action, args}` | yes |
| `block_ip` | `ip`, `duration_hours` | `{status, action, args}` | yes |
| `revoke_sessions` | `principal` | `{status, action, args}` | yes |
| `isolate_host` | `host_id` | `{status, action, args}` | yes |
| `create_ticket` | `title`, `severity` | `{status, action, args}` | no |
| `notify` | `channel`, `message` | `{status, action, args}` | no |

The retrieving capability (hybrid RAG search) is the read-only counterpart, exposed through the
`DocRetriever` port (`investigation/ports.py`) and implemented by the `Investigator`.

## Swapping the adapter without touching the agent

- **Local adapter (today):** `app/adapters/local/mock_tools.py` registers tools whose `run`
  returns a simulated result (`_simulate`) — no real system is touched. This is enough to exercise
  the agent + approval + MCP flow end to end.
- **Production adapter (prepared):** `app/adapters/prod/` is the home for wrappers that call the
  real response systems — `block_ip` over the firewall's REST API, `disable_credential` over the
  IAM gRPC service, `isolate_host` over the EDR API. A tool can even be *hybrid* (one REST, one
  gRPC) because the medium is hidden behind `run`.

Because the Remediator, the deterministic policy gate and the human-in-the-loop guardrail all
depend only on the `ToolRegistry` port, replacing the local registry with a production one changes
no agent logic: the orchestrator is handed a different `ToolRegistry` at wiring time. The
dependency rule holds — the library never imports the adapter (see `docs/MODULE_MAP.md`).

## Bounded execution (sandboxing)

Every tool call runs through `investigation/sandbox.py` (`run_tool_sandboxed`), which executes
`tool.run` under a wall-clock limit and captures any exception: a tool that hangs or raises returns
a controlled `{"status": "aborted", "reason": ...}` instead of propagating or blocking the run, and
the abort is logged. This is the in-process guardrail.

For production, the isolation gets stronger: each action runs in an **ephemeral container** (or a
WASM runner) with CPU/memory/IO quotas and a **controlled egress** allow-list, so a response tool
can reach only its target system and cannot exceed its resource budget. The `run` port stays the
same, so swapping the local timeout wrapper for a container runner changes no agent logic.

## Verification

`tests/test_human_approval.py` and `tests/test_tool_policy.py` run the full propose → policy gate →
approval → execute flow against the local mock registry, proving the contract is exercised without
any real system. `tests/test_sandbox.py` covers the timeout/abort guardrail.
