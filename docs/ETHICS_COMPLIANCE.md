# Ethics, alignment and regulatory framing

This frames the copilot against alignment practice and the main AI governance regimes. It is an
encuadre for a final project, not a claim of formal compliance.

## Alignment

- **How the base model is aligned:** the local LLM is aligned upstream through RLHF and
  Constitutional-AI-style training. This project does not fine-tune; it constrains behaviour at the
  system level.
- **System-level alignment in this repo:** grounding enforcement (`validation/grounding.py`) keeps
  the report tied to evidence; the report prompt (`prompts/report.py`) forces hedged hypotheses
  instead of confident fabrication; the injection guard and policy gate keep untrusted content and
  tool actions within policy; human-in-the-loop keeps a person accountable for any destructive step.

## Ethical risks and mitigations

| Risk | In this system | Mitigation (in the repo) |
| --- | --- | --- |
| Biased / wrong remediation | A skewed or hallucinated action recommendation | Grounding guard + citations; human approval on destructive actions (`investigation/approval.py`) |
| Misinformation in the report | A confident but unsupported claim | Grounding judge rejects ungrounded claims; hedged-hypothesis prompting |
| Privacy / PII exposure | Alert and incident data can contain user/host identifiers | Audit logs avoid dumping documents/credentials; PII redaction is a known gap (T19) |
| Lack of transparency | An analyst can't tell why an action was proposed | Per-step audit trail with `execution_id`; citations on every claim |
| Over-automation | Acting without human judgement | No destructive action runs without approval; the report is shown before actions |

## Model card (short)

- **Purpose:** assist a SOC analyst investigating a structured SIEM alert; produce a grounded, cited
  report and a proposed, human-gated response plan.
- **Users:** SOC analysts (supervised use).
- **Data:** a curated local security corpus (MITRE ATT&CK, playbooks, runbooks, past incidents) and
  the structured alert. No training on user data.
- **Architecture:** hexagonal core (agents, hybrid RAG, validation) with a local LLM via Ollama.
- **Limitations:** depends on corpus coverage and local-LLM quality; proposals are advisory and
  require human approval; no PII redaction yet; actions are mocked in this build.
- **Out of scope:** autonomous destructive actions; use as sole decision-maker.

## Regulatory framing

- **NIST AI RMF** — GOVERN/MAP/MEASURE/MANAGE; see `docs/GOVERNANCE.md` for the governance sheet and
  risk score.
- **ISO/IEC 42001** — AI management-system framing at the organization level; governance sheet maps
  the oversight and accountability mechanisms.
- **EU AI Act (2024)** — risk-tiered. A security-automation copilot that can trigger operational
  actions would sit in a higher-risk tier, which is why human oversight, logging and traceability
  are built in. The tendency to legislate is strongest in regulated sectors (e.g. banking).

Related: `docs/GOVERNANCE.md` (T03), `docs/ATTACK_SURFACE.md` (T01/T02/T08), audit report (T15).
