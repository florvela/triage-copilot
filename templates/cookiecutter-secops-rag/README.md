# Cookiecutter: secops-rag-copilot

A minimal [Cookiecutter](https://cookiecutter.readthedocs.io/) template that stamps the
hexagonal structure of this project, with the class-1 options (`llm_provider`, `use_rag`,
`vector_store`, `use_memory`, `agent_or_graph`, `interface`, `use_mcp`) exposed in
`cookiecutter.json`. It is a **standardiser for new projects**, not a build step for this
repo — this repo is the reference implementation the template is distilled from.

## Use

```bash
pip install cookiecutter
cookiecutter templates/cookiecutter-secops-rag
```

Answer the prompts; Cookiecutter renders `{{cookiecutter.project_slug}}/` into a new
project directory with the chosen options baked into its config and layout.

## What it generates

```
<project_slug>/
  README.md
  config/config.json          # RAG/LLM params, no secrets
  .env.example                # env-only secrets
  src/<package_name>/
    rag/        # retrieval (sparse/dense/hybrid per use_rag)
    agents/     # planner / investigator / judge / remediator (per agent_or_graph)
    llm/        # provider client (per llm_provider)
    validation/ # input/output guards
  src/app/
    api/ | cli  # per interface
    eval/       # golden + report-quality metrics
    adapters/   # mcp, mlflow tracer (per use_mcp)
```

The rendered layout mirrors `docs/MODULE_MAP.md`: domain (ports) under
`src/<package>/`, adapters under `src/app/adapters/`.
