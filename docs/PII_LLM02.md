# PII anonymization and minimization (LLM02)

OWASP LLM02 (sensitive-information disclosure) is the #2 risk. SIEM alerts, the
`matched_event` and the retrieved corpus carry identifiers (users, IPs, hosts, principals,
accounts, secrets) that must not reach the generative LLM in the clear.

Implemented in `src/triage_copilot/validation/pii.py` and wired into the orchestrator behind
`pii.enabled` (default **OFF** — the alert, event and context reach the LLM exactly as
before). The LangGraph engine (non-default) does not apply it.

## Anonymization behind reference tokens

`PiiVault` pseudonymizes each PII value behind a stable reference token (`<USER_1>`,
`<IP_1>`, `<PRINCIPAL_1>`, `<ACCOUNT_1>`, `<SECRET_1>`, `<ARN_1>`, `<EMAIL_1>`, `<MAC_1>`,
`<HOST_1>`). Detection is two-layered:

- **Regex** over string values: emails, IPv4/IPv6, MAC, AWS keys (`AKIA...`), bearer tokens,
  private keys, ARNs.
- **Key-name** mapping for free-form identifiers a regex cannot spot (`actor_user_name`,
  `*principal*`, `account_id`, `hostname`, `access_token`, ...). Kept narrow so semantic
  fields (`activity_name`, `rule_name`, `category_name`) are preserved.

The real value lives only in the vault — the "protected store the LLM never accesses". The
anonymized view feeds the planner, investigator queries, report, judge and remediator.
Retrieval and the injection screen keep using the real event (local models, no generative
LLM). `pii_masked` is audited with the categories and count, never the clear values.

## Actions operate on references, resolved at the boundary

The remediator proposes actions with the tokens it saw (e.g. `block_ip(ip="<IP_1>")`). The
real value is reconstructed only at the action boundary: `run_with_approval(..., resolve=...)`
calls `PiiVault.resolve_args` immediately before the tool runs, so the tool acts on the real
identifier while the ReAct trace, the audit trail and the approval prompt only ever show the
token. This is the class pattern: IDs/hashes to the model, a reconstruction step at the tool.

## Triangulation defense (minimization)

Even without a single PII field, several quasi-identifiers (user + host + IP + timestamp)
can re-identify a person by cross-linking. `triangulation_risk(event)` counts the distinct
quasi-identifier dimensions present and returns a `low`/`medium`/`high` level (audited with
`pii_masked`). With `pii.minimize=true`, `minimize_event` drops empty/placeholder fields
before anonymization, cutting the field surface available for triangulation. Pseudonymizing
each quasi-identifier with a per-value token (no shared salt exposed to the model) further
breaks cross-linking across fields.
