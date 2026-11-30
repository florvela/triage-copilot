# Access control — role-based tool filtering (AI/MCP gateway)

Which response actions a user can run must be decided **outside the LLM**, by role, so that no prompt
injection can elevate privilege. This is the direct answer to the roles/permissions question of the
class: the permission filter is a contract between systems, not a rule the model is asked to follow.

## Design

A local **gateway** sits in front of the agent (`app/adapters/local/tool_access.py`). Before the
tools are handed to the Remediator, the registry is filtered to the set the user's role is granted:

| Role | Tools exposed | Destructive? |
| --- | --- | --- |
| `viewer` | (none) | no |
| `analyst` | `create_ticket`, `notify` | no |
| `responder` | all of the above + `block_ip`, `revoke_sessions`, `disable_credential`, `isolate_host` | yes |

Deny-by-default: an unknown role receives an empty registry. The policy is data
(`ROLE_TOOLS`), reusable from `app/config.py` for per-deployment roles/keys.

## Why this resists prompt injection

A tool a role is not granted is **absent from the registry** that role's agent receives, so it never
appears in the system prompt (`SysPrompt = BaseSysPrompt + Tooling`) and the model cannot select it.
Even if a crafted alert or poisoned document tricks the model into *proposing* a destructive action,
the deterministic policy gate (`investigation/approval.py` `_policy_reject`) rejects any tool not in
the allow-list it was given. Enforcement lives in the adapter, not in the prompt —
`tests/test_tool_access.py` proves an analyst's injected `block_ip` is rejected.

Filtering by role before injection also reduces context noise and tokens (fewer tool schemas), which
compounds with semantic tool discovery (`docs/`; T18).

## Where a full gateway would extend this

A production AI gateway (LiteLLM is the class's preferred option) or an MCP gateway would add, in the
same proxy layer: authentication (OAuth / JWT), provider routing (unify local Ollama and Bedrock),
guardrails and observability. The role → tool filtering above is the access-control slice of that
gateway, prototyped locally.
