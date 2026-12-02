from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

from triage_copilot.config import LLMSettings, PipelineConfig, Settings


def _load_pipeline(config_path: Path) -> PipelineConfig:
    data = json.loads(config_path.read_text(encoding="utf-8"))
    return PipelineConfig.model_validate(data)


def _llm_model() -> str:
    """Default model per provider: Bedrock uses a cheap model, Ollama a local one."""
    if os.getenv("LLM_PROVIDER", "ollama").lower() == "bedrock":
        return os.getenv("BEDROCK_MODEL", "amazon.nova-lite-v1:0")
    return os.getenv("OLLAMA_MODEL", "llama3.1:8b")


# Model tiering: a cheap/fast model for query decomposition, a more capable one for
# judging evidence and writing the grounded report. Concrete model names per tier come
# from env (e.g. LLM_MODEL_FAST, LLM_MODEL_REASONING) or per-role overrides.
ROLE_TIERS: dict[str, str] = {
    "planner": "fast",
    "investigator": "fast",
    "judge": "reasoning",
    "remediator": "reasoning",
    "report": "reasoning",
}


def _role_models() -> dict[str, str]:
    """Per-role model overrides, resolved for the active provider.

    A role's model is taken from, in order: ``LLM_MODEL_<ROLE>`` (provider-agnostic),
    the provider-specific ``OLLAMA_MODEL_<ROLE>`` / ``BEDROCK_MODEL_<ROLE>``, or the
    per-tier default ``LLM_MODEL_<TIER>`` (e.g. ``LLM_MODEL_FAST``). Roles without an
    override fall back to ``settings.llm.model``.
    """
    provider = os.getenv("LLM_PROVIDER", "ollama").upper()
    out: dict[str, str] = {}
    for role, tier in ROLE_TIERS.items():
        value = (
            os.getenv(f"LLM_MODEL_{role.upper()}")
            or os.getenv(f"{provider}_MODEL_{role.upper()}")
            or os.getenv(f"LLM_MODEL_{tier.upper()}")
        )
        if value:
            out[role] = value
    return out


def _gateway_models() -> list[str]:
    """Ordered model fallback chain for the LiteLLM gateway (comma-separated env)."""
    raw = os.getenv("LITELLM_GATEWAY_MODELS", "")
    return [m.strip() for m in raw.split(",") if m.strip()]


def _gateway_allowed_tools() -> set[str] | None:
    """MCP allow-list for the virtual key (comma-separated tool names); unset = all tools."""
    raw = os.getenv("LITELLM_ALLOWED_TOOLS", "")
    names = {t.strip() for t in raw.split(",") if t.strip()}
    return names or None


@lru_cache
def get_settings() -> Settings:
    load_dotenv()
    config_path = Path(os.getenv("CONFIG_PATH", "config/config.json"))
    return Settings(
        config_path=config_path,
        log_dir=Path(os.getenv("LOG_DIR", "logs")),
        llm=LLMSettings(
            backend=os.getenv("LLM_BACKEND", "langchain"),
            provider=os.getenv("LLM_PROVIDER", "ollama"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            model=_llm_model(),
            temperature=float(os.getenv("LLM_TEMPERATURE", "0.2")),
            seed=int(os.environ["LLM_SEED"]) if os.getenv("LLM_SEED") else None,
            region=os.getenv("AWS_REGION") or os.getenv("BEDROCK_REGION"),
            guardrail_id=os.getenv("BEDROCK_GUARDRAIL_ID") or None,
            guardrail_version=os.getenv("BEDROCK_GUARDRAIL_VERSION") or None,
            max_tokens=int(os.getenv("BEDROCK_MAX_TOKENS", "1024")),
            models=_role_models(),
            cache_ttl=float(os.getenv("LLM_CACHE_TTL", "0")),
            gateway_enabled=os.getenv("LITELLM_GATEWAY", "0") not in ("0", "", "false", "False"),
            gateway_url=os.getenv("LITELLM_GATEWAY_URL") or None,
            gateway_key=os.getenv("LITELLM_VIRTUAL_KEY") or None,
            gateway_models=_gateway_models(),
            gateway_max_calls=int(os.getenv("LITELLM_MAX_CALLS", "0")),
            gateway_max_ms=float(os.getenv("LITELLM_MAX_MS", "0")),
            gateway_max_tokens=int(os.getenv("LITELLM_MAX_TOKENS", "0")),
            gateway_rate_limit=int(os.getenv("LITELLM_RATE_LIMIT", "0")),
            gateway_rate_window=float(os.getenv("LITELLM_RATE_WINDOW", "60")),
            gateway_allowed_tools=_gateway_allowed_tools(),
        ),
        hf_token=os.getenv("HF_TOKEN") or None,
        pipeline=_load_pipeline(config_path),
    )


if __name__ == "__main__":
    print(get_settings().model_dump_json(indent=2))
