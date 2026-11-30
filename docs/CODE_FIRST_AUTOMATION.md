# Code-first automation

A security copilot runs in a critical domain, so its flows must be versioned, its runs
reproducible, its tests more than fixed examples, and its prompts free of anti-patterns. This is
the code-first alternative to low-code/visual tools: everything lives in Git and is reviewable.

## Flow DSL (pipeline as data)

`investigation/flow_dsl.py` declares the agent pipeline as a `FlowSpec` — steps with an agent and
their (conditional) successors — instead of imperative wiring. The default flow is serialized to
`config/flow.json`:

```
planner ──► investigator ──► judge ──(verdict_ready)──► remediator
                               └──(evidence_weak)──► investigator   # reinvestigate
```

`validate_flow(spec)` checks the topology against the statechart (`investigation/statechart.py`),
the single source of truth for phases and transitions: every target exists, the agent set matches
the graph nodes, and each conditional edge corresponds to a declared statechart transition — so
the declared flow cannot drift from the executable graph or invent transitions the state model
forbids. It is advisory/additive: the orchestrator and LangGraph builder remain the executors.

```bash
python -m triage_copilot.investigation.flow_dsl config/flow.json   # prints + validates, exit 1 if invalid
```

## Event-sourced replay

The audit sink records each run as an ordered event stream. `investigation/replay.py` folds those
events back into a `ReplayedInvestigation` (plan, evidence, classification, grounding, actions,
guardrail firings, halts, completion, timeline) — a deterministic reconstruction from the log
alone, with no live LLM or re-retrieval, which makes a hard-to-reproduce run debuggable. The fold
is pure domain; reading the JSONL is the adapter's job.

```bash
python -m app.adapters.local.audit_report --replay <execution_id> [LOG_DIR]
```

## Prompt linter

`validation/prompt_linter.py` statically scans prompt files for secrets (API keys, private keys,
hardcoded credentials), contact leaks (emails), prompt-injection phrasing, leftover dev markers
(`TODO`/`FIXME`), credential placeholders, and redundant duplicate instruction lines. It gates CI
and exits non-zero on any finding:

```bash
python -m triage_copilot.validation.prompt_linter src/triage_copilot/prompts
```

## Property-based testing

`tests/test_properties.py` asserts invariants over generated inputs (Hypothesis), not just fixed
examples: RRF never invents or drops a document and always orders by descending score; technique
inference is a de-duplicated subset of the ids actually present. Hypothesis is an optional dev
dependency (`.[dev]`); the module skips cleanly when it is absent. This is the minimal wired-up
harness — the place to grow coverage, kept small on purpose.
