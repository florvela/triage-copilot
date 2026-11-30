# NIST AI RMF instrumentation (MAP / MEASURE / MANAGE)

`src/app/eval/nist_rmf.py` is a runner that collects the project's existing evaluation
metrics and groups them by NIST AI RMF function. GOVERN is transversal and already covered
by the audit trail and the audit report (`app/adapters/local/audit_report.py`); this runner
instruments the three operational functions.

```
python -m app.eval.nist_rmf [LOG_DIR]
```

It prints the grouped report and writes `LOG_DIR/nist_rmf_report.json`.

## MAP — context and risk register

`_MAP_CONTEXT` records what the system is (agentic multi-agent SIEM triage copilot, local,
destructive actions simulated). `_RISK_REGISTER` enumerates the risks, each wired to the
OWASP LLM/Agentic entry, the MEASURE axis and metric that watches it, and the MANAGE
mitigation already in place (R1 prompt injection, R2 sensitive-info disclosure, R3 excessive
agency, R4 human oversight, R5 retrieval quality, R6 operation / unbounded consumption).

## MEASURE — three axes (TEVV)

Reuses the existing evaluators rather than inventing new ones:

- **Quality** — retrieval metrics (P/R/nDCG/MRR) via `app.eval.run` + `app.eval.metrics`
  over `goldens.json`. Needs the corpus and local models; reported as `unavailable` when
  they cannot be loaded. Report grounding/citation (`report_quality.py`) and alert
  classification (`classify_eval.py`) are catalogued as live-LLM TEVV metrics.
- **Security** — injection detection rate and false-positive rate via `injection_eval.py`
  (deterministic), plus a deterministic control probe over the real `run_with_approval`
  policy gate: unknown tool rejected, bad argument rejected, destructive action pends for a
  human, non-destructive action executes.
- **Operation** — audit/guardrail/anomaly counts read back from the audit stream via
  `audit_report.summarize` (errors, incidents, degradation signals).

The `catalog` field maps each metric to its module, axis, and whether it runs offline or
needs the live LLM pipeline.

## MANAGE — prioritization and mitigation

`build_manage` orders the risks security > quality > operation (OWASP LLM Top 10 priority),
attaches each risk's measured value and its mitigation, and surfaces the operational
monitoring summary. Every mapped risk has an associated metric (MEASURE) and a mitigation
(MANAGE).
