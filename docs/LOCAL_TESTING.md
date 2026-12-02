# Local testing guide

How to run and verify the whole system on your machine. Commands assume the repo root as the
working directory and the virtualenv active.

## 0. Prerequisites

- Python 3.13 (pinned in `.python-version`).
- Create and activate the virtualenv, then install dependencies (needs internet once):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

The embedding and cross-encoder models download from Hugging Face on first use and are cached
locally; afterwards retrieval runs offline.

### Required: local LLM (Ollama)

The agents (planner, judge, report writer) use a local LLM, so a reachable backend is required for
the CLI and API (steps 5–6):

```bash
# install Ollama from https://ollama.com, then:
ollama pull llama3.1:8b
```

`build_llm` tries the backend selected by `LLM_BACKEND` (`native` by default) and automatically
falls back to the other backend (`langchain`) if the first is unreachable. If neither answers, the
run aborts with an error pointing to this setup.

Values are read from `.env` (`OLLAMA_BASE_URL`, `OLLAMA_MODEL`).

## 1. Unit tests

```bash
pytest -q
```

Covers RRF fusion, chunking (size + overlap), metadata filtering, retrieval metrics, the injection
guard and alert schema validation.

## 2. Configuration loads

```bash
python -m app.config
```

Prints the merged configuration (`config/config.json` + `.env`).

## 3. Retrieval evaluation

```bash
python -m app.eval.run
```

Runs the golden queries and reports precision@k, recall@k, nDCG@k (k=5,10) and MRR, both as a
baseline and with the MITRE technique filter applied. First run downloads the models.

## 4. Injection-detection evaluation

```bash
python -m app.eval.injection_eval
```

Scores the labelled adversarial/benign samples and reports detection rate and false-positive rate.
This one runs fully offline (no models needed).

## 5. End-to-end on a single alert (CLI)

```bash
python -m app.cli fixtures/alerts/mfa_console_signin.json
```

Validates the alert, runs the multi-agent investigation and prints the report, citations and run
metadata (`grounded`, `iterations`, `flagged_chunks`, `execution_id`).

The flow is ordered so the analyst decides with the report in hand: the **investigation report**
(and its grounding status) is shown first, then the Remediator proposes response actions. **Destructive**
ones (block an IP, revoke sessions, disable a credential, isolate a host) prompt for approval in the
terminal (`[y/N]`); non-destructive ones (create a ticket, notify) run directly. Finally a **closure
note** summarizes the incident and the actions actually taken. The tools are mocked — they log to
`logs/security.jsonl` and return a simulated result, touching no real system. Over the API the actions
come back with status `pending_approval` instead of prompting.

To see the injection guard in action, use the adversarial fixture: the suspicious `matched_event`
is logged as `injection_suspected` in `logs/security.jsonl`.

```bash
python -m app.cli fixtures/alerts/mfa_console_signin_injection.json
```

## 6. API

```bash
uvicorn app.api.main:app --reload
```

`--reload` is for development only. The model, indices and tools are loaded **once** at
startup (`lifespan`) and reused across requests (warm load) — never reloaded per request,
which would add a model-load latency to every call.

In another terminal:

```bash
curl -s localhost:8000/health

curl -s -X POST localhost:8000/investigate \
  -H 'content-type: application/json' \
  -d @fixtures/alerts/mfa_console_signin.json | python -m json.tool
```

`/health` reports the readiness of each critical dependency (`index`, `reranker`, `llm`,
`guard`, `tools`) and returns HTTP 503 until all are loaded, so it is a reliable pre-flight
check before serving alerts. A malformed alert (missing field, oversized text) returns
HTTP 422 with the validation errors.

## What runs offline vs. needs setup

| Step | Needs internet once | Needs Ollama |
| --- | --- | --- |
| Unit tests | no | no |
| Injection eval (step 4) | no | no |
| Retrieval eval (step 3) | yes (model download) | no |
| CLI / API (steps 5–6) | yes (model download) | required |

## Sandboxing and secrets

The copilot runs a local LLM and tools that simulate security actions. Any tool execution (and, in a
future adapter, real actions) should run isolated and without direct access to host secrets — the
operational counterpart of ASI05 (unexpected code execution).

**Run in a restricted container.** Build an image from the repo and run with least privilege:

```bash
docker build -t secops-copilot .
docker run --rm -it \
  --read-only --tmpfs /tmp \
  --cap-drop ALL --security-opt no-new-privileges \
  --network none \
  --env-file .env \
  secops-copilot python -m app.eval.injection_eval
```

- `--network none` for steps that must not reach the network (unit tests, injection eval). The CLI
  and API need the Ollama host, so grant only that reachability (a user-defined network to the
  Ollama container), nothing else.
- `--read-only` + `--tmpfs /tmp` + `--cap-drop ALL` + `no-new-privileges` keep the tool runtime from
  writing the host or escalating.
- Mount only what a step needs; do not mount the host home or credential directories.

**Secrets stay out of the code.** There are no hardcoded secrets: every value is read from the
environment in `src/app/config.py` (`OLLAMA_*`, `AWS_REGION`, `BEDROCK_*`, `HF_TOKEN`), with
`.env.example` as the template and `.env` gitignored. The MCP/mock tools
(`app/adapters/local/mock_tools.py`) take only their declared parameters and never read host
environment secrets. In a production adapter, inject credentials via a secrets manager at the tool
boundary, not through the agent context.

## Where things are written

- `logs/security.jsonl` — audit events (gitignored). Deleted safely between runs.
- `logs/app.log` — the run trace (same per-module logging as the console, no color), gitignored.
- Model weights — cached by Hugging Face outside the repo.
