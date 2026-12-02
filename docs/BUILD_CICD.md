# Build time and CI/CD

Python builds are among the heaviest parts of the delivery loop (large images, slow dependency
resolution). This project optimises three things: dependency install speed (`uv`), image size
(multi-stage, slim), and a repeatable pipeline (CI with lint/tests + a staging gate).

## Fast installs with uv

[`uv`](https://github.com/astral-sh/uv) is a Rust-based resolver/installer, a near drop-in for
`pip` that is typically an order of magnitude faster, which matters most at build time.

```bash
# Local: create a venv and install the package (+ dev extras) with uv
uv venv
uv pip install -e '.[dev]'
uv run pytest -q
```

`setup.sh` (pip-based) still works unchanged; `uv` is the faster path and the one CI and the
Docker build use. To compare on this repo: time a cold `pip install -r requirements.txt` against
`uv pip install -r requirements.txt` in a clean venv — the heavy wheels (torch, transformers) are
where uv's parallel downloads and cache win.

## Multi-stage, slim Docker image

`Dockerfile` has two stages:

1. **builder** (`python:3.13-slim` + the pinned `uv` binary) resolves and installs all
   dependencies into a self-contained venv at `/opt/venv`, then installs the package itself. The
   `requirements.txt` layer is cached, so dependency installs only re-run when it changes.
2. **runtime** (`python:3.13-slim`) copies only `/opt/venv` and `src/` from the builder — no `uv`,
   no build caches — and runs as a non-root user (`appuser`, uid 10001).

```bash
docker build -t triage-copilot .
docker run --rm --env-file .env triage-copilot
```

Secrets are never baked in: `.env` is injected at run time (`--env-file`).

## CI pipeline (`.github/workflows/ci.yml`)

On every push to `main` and every pull request the `test` job:

1. installs `uv` (cached) and Python 3.13,
2. installs the project with `uv pip install -e '.[dev]'`,
3. runs a compile check (`compileall`),
4. runs the **prompt linter** over `src/triage_copilot/prompts` and fails on secrets / injection
   anti-patterns (prompts are versioned code),
5. runs the unit + integration suite (`pytest`).

## Staging before production

The `staging` job runs only on `main`, **gated on the tests passing** (`needs: test`), and targets
a protected `staging` GitHub environment. It builds the image tagged with the commit SHA and is the
hook for the real deploy + an exhaustive evaluation run against staging (replaying representative
alerts, checking grounding/latency) before the artifact is promoted to production. Promotion is a
separate, manually approved step so production never receives an un-evaluated build.
