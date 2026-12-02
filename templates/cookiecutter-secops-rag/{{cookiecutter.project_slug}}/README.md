# {{ cookiecutter.project_name }}

Generated from the `secops-rag-copilot` Cookiecutter template.

- LLM provider: `{{ cookiecutter.llm_provider }}`
- Retrieval: `{{ cookiecutter.use_rag }}` (vector store: `{{ cookiecutter.vector_store }}`)
- Orchestration: `{{ cookiecutter.agent_or_graph }}`
- Interface: `{{ cookiecutter.interface }}`
- Long-term memory: `{{ cookiecutter.use_memory }}`
- MCP tools: `{{ cookiecutter.use_mcp }}`

## Layout

Hexagonal: the domain (`src/{{ cookiecutter.package_name }}/`) defines ports; concrete
adapters live under `src/app/adapters/`. Parameters are in `config/config.json`; secrets
come from the environment (see `.env.example`), never from the repo.

## First run

1. `python -m venv .venv && . .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill the secrets.
4. Build the indexes from your corpus, then run one alert through the pipeline.
