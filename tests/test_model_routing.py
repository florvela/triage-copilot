from types import SimpleNamespace

from app.config import _role_models
from triage_copilot.llm.client import _resolve_model


def _settings(models: dict[str, str], default: str):
    return SimpleNamespace(llm=SimpleNamespace(models=models, model=default))


def test_per_role_override_wins(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.setenv("LLM_MODEL_PLANNER", "llama3.1:8b-instruct-q4")
    models = _role_models()
    assert models["planner"] == "llama3.1:8b-instruct-q4"


def test_tier_default_applies_to_role(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "ollama")
    monkeypatch.delenv("LLM_MODEL_PLANNER", raising=False)
    monkeypatch.setenv("LLM_MODEL_FAST", "qwen2.5:3b")
    monkeypatch.setenv("LLM_MODEL_REASONING", "llama3.1:8b")
    models = _role_models()
    assert models["planner"] == "qwen2.5:3b"  # fast tier
    assert models["judge"] == "llama3.1:8b"  # reasoning tier


def test_resolve_model_routes_and_falls_back():
    settings = _settings({"planner": "small", "report": "big"}, "default")
    assert _resolve_model(settings, "planner") == "small"
    assert _resolve_model(settings, "report") == "big"
    assert _resolve_model(settings, "judge") == "default"  # no override
    assert _resolve_model(settings, None) == "default"


def test_changing_the_map_changes_the_model():
    before = _settings({"judge": "small"}, "default")
    after = _settings({"judge": "big"}, "default")
    assert _resolve_model(before, "judge") == "small"
    assert _resolve_model(after, "judge") == "big"
