# Devolución mapping — recommendation → backlog task → code

Closing map for the final submission. It crosses each recommendation from the professor's
initial review (`notas/devolucion-inicial.md`) with the backlog task that addresses it and the
module/file where it lives. The four axes were: **Judge**, **Evaluación**, **Seguridad**,
**Trazabilidad**.

## 1. Judge — explicit evidence-evaluation criteria and insufficient-evidence handling

| Recommendation | Task | Where it is solved |
| --- | --- | --- |
| Define explicit criteria to evaluate the evidence | GEN-T01 | `src/triage_copilot/agents/judge.py` (`JudgeVerdict`, `Decision`, `CRITERIA`, `Judge.classify`), `src/triage_copilot/prompts/judge.py` (`CLASSIFY_SYSTEM`) |
| Structured, validated verdict (not free text) | GEN-T01 | `JudgeVerdict` Pydantic model with `decision`, `confidence`, `rationale`, `criteria_scores`, `citations`, `missing_evidence`; `_coerce_verdict` fallback |
| Wire the verdict into the flow + audit | GEN-T01 | `src/triage_copilot/investigation/orchestrator.py` (`classified` audit event, `InvestigationResult.classification`) |
| Handle "insufficient evidence" (abstain) — decision made by code, not the LLM | GEN-T02 | `src/triage_copilot/agents/judge.py` (`finalize_decision`), thresholds in `src/triage_copilot/config.py` (`Judge.min_confidence`, `min_coverage`) + `config/config.json` |
| Report the missing evidence and next steps when abstaining | GEN-T02 | `src/triage_copilot/prompts/report.py` (`missing_evidence_section`), appended in `orchestrator.py` when `decision == inconclusive` |

## 2. Evaluación — retrieval, response quality and alert classification metrics

| Recommendation | Task | Where it is solved |
| --- | --- | --- |
| Retrieval metrics (P@k, R@k, nDCG@k, MRR) with goldens | GEN-T03 | `src/app/eval/metrics.py`, `src/app/eval/run.py`, `src/app/eval/goldens.json` |
| Response quality: faithfulness, citation accuracy, answer relevance, coverage | GEN-T04 | `src/app/eval/report_quality.py` (`resolve_citations`, `subquestion_coverage`, `answer_relevance`, `faithfulness`, `report_quality`) |
| Alert classification metrics (incident / FP / inconclusive) with labelled cases | GEN-T05 | `src/app/eval/classify_eval.py` (`confusion_matrix`, `classification_metrics`), labels in `src/app/eval/alert_goldens.json` |

## 3. Seguridad — tool-execution restrictions outside the LLM and simulated remediation

| Recommendation | Task | Where it is solved |
| --- | --- | --- |
| Tool-execution restrictions outside the LLM (allow-list / policy) | GEN-T06 | `src/triage_copilot/investigation/approval.py` (`_policy_reject`), `src/triage_copilot/investigation/policy.py` (`decide`) |
| Human-in-the-loop gating for destructive actions | GEN-T06 | `approval.py` (`run_with_approval`), policy gate in `orchestrator.py._remediate` |
| Simulate remediation actions (dry-run, no real effects) | GEN-T07 | `src/app/adapters/local/mock_tools.py` behind the `ToolRegistry` port |
| Full audit of decisions and actions | GEN-T08 | `src/app/adapters/local/audit.py` (append-only JSONL, `execution_id`), `evidence_selected` + `classified` events in `orchestrator.py` |

## 4. Trazabilidad — record and analyse agent behaviour (MLflow, local)

| Recommendation | Task | Where it is solved |
| --- | --- | --- |
| Use MLflow/LangSmith to record and analyse agent behaviour | GEN-T09 | `src/triage_copilot/investigation/ports.py` (`Tracer` port), `src/app/adapters/local/mlflow_tracer.py` (`MLflowTracer`, `NoOpTracer`, `build_tracer`, `log_investigation`) |
| Local, no API key, optional dependency | GEN-T09 | `file:./mlruns` store, lazy import with no-op fallback; `requirements-mlflow.txt` |
| Per-run params, metrics and per-agent traces | GEN-T09 | `log_investigation` (reuses the `MeteredLLM` stats and the ReAct trace), wired in `src/app/cli.py` |

## How to run the evaluations

```bash
# Retrieval metrics (pre/post rerank, with/without MITRE filter)
python -m app.eval.run

# Alert classification metrics (end-to-end, needs Ollama running)
python -m app.eval.classify_eval

# Optional run tracing (install first; then inspect with `mlflow ui`)
pip install -r requirements-mlflow.txt
```
