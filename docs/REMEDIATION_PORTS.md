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

## Isolated sandbox for agent-generated calculations

Besides fixed tools, an agent sometimes needs a one-off deterministic calculation over
*already-retrieved* evidence (count events, correlate extracts, compare lists) that is wrong to
delegate to the LLM (it hallucinates / costs) and not worth a rigid tool. `SandboxExecutor`
(`investigation/ports.py`) is the port for this; `ProcessSandbox` / `run_python_sandboxed`
(`investigation/sandbox.py`) is the local adapter.

**Why strong isolation is mandatory.** Letting an agent run generated code is a large attack
surface (a real-world breach began in a sandbox). The executor therefore:

- runs the code in a **separate process** launched as `python -I -B -S` — no inherited environment,
  no `PYTHONPATH`, no user site, no site customizations;
- exposes a **restricted builtins set only** (pure computation: `sum`, `len`, `sorted`, ...), with
  **no `__import__`, `open`, `eval`, `exec`, `compile` or `input`**, so the code cannot import
  `socket`/`os`, read or write files, or reach the network;
- operates **only on the `context` passed in** — it never receives a handle to the data source;
- applies **POSIX resource limits** before executing: `RLIMIT_CPU` (CPU-time cut, enforced by the
  kernel with `SIGXCPU`), `RLIMIT_AS` (address space / memory) and `RLIMIT_FSIZE = 0` (no file
  writes), plus a **wall-clock `timeout`** on the parent as the backstop for a process that blocks
  on I/O rather than burning CPU;
- returns a controlled `SandboxResult` (`ok` / `error` / `aborted`) — a malicious or infinite
  calculation is cut and surfaced, never propagated.

**Platform limits (documented).** `RLIMIT_CPU` and `RLIMIT_FSIZE` are honoured on both Linux and
macOS/darwin. `RLIMIT_AS` is reliably enforced on Linux but **not** on macOS, so on darwin the
memory cap is best-effort and the wall-clock timeout + CPU limit are the effective cuts. The
restricted builtins block imports at the language level rather than via kernel seccomp; a
production deployment should still run this inside the ephemeral container / egress allow-list
described above for defence in depth. Tool outputs from the sandbox are screened by the injection
guard (`validation/injection_guard.py`) before re-entering the agent context.

## Verification

`tests/test_human_approval.py` and `tests/test_tool_policy.py` run the full propose → policy gate →
approval → execute flow against the local mock registry, proving the contract is exercised without
any real system. `tests/test_sandbox.py` covers the timeout/abort guardrail.
