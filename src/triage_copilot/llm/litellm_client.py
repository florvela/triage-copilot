"""LiteLLM backend: a single access layer to LLM providers behind the :class:`LLMClient` port.

LiteLLM is an OPTIONAL dependency (``requirements-gateway.txt``); it is imported lazily so the
base project keeps running on the native Ollama backend. By default this routes to the local
Ollama server (``ollama/<model>``), so it stays local and needs no API key. When a LiteLLM
proxy is configured (``gateway_url``), calls go through that OpenAI-compatible endpoint with a
virtual key instead, which is how the gateway in :mod:`triage_copilot.llm.litellm_gateway`
centralises budgets, rate limiting and fallbacks.
"""

from __future__ import annotations

from triage_copilot.llm.client import LLMUnavailable, _extract_json


def _load_litellm():
    try:
        import litellm
    except ImportError as exc:  # pragma: no cover - optional dependency
        raise LLMUnavailable(
            "LiteLLM backend requires 'litellm' (see requirements-gateway.txt)"
        ) from exc
    # Keep the library quiet and local: no telemetry, no implicit retries beyond our own.
    litellm.telemetry = False
    litellm.drop_params = True
    return litellm


class LiteLLMClient:
    """Route generation through LiteLLM to a local Ollama model (or a LiteLLM proxy)."""

    def __init__(
        self,
        base_url: str,
        model: str,
        *,
        gateway_url: str | None = None,
        api_key: str | None = None,
        timeout: int = 120,
    ) -> None:
        self._litellm = _load_litellm()
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._gateway_url = gateway_url.rstrip("/") if gateway_url else None
        self._api_key = api_key
        self._timeout = timeout

    def _call_kwargs(self, model: str) -> dict:
        if self._gateway_url:
            # OpenAI-compatible LiteLLM proxy: the model name is resolved by the proxy and the
            # virtual key carries the budget / rate limit / routing policy.
            return {
                "model": f"openai/{model}",
                "api_base": self._gateway_url,
                "api_key": self._api_key or "sk-local",
            }
        # Direct to the local Ollama daemon, no proxy and no key.
        return {"model": f"ollama/{model}", "api_base": self._base_url}

    def _complete(self, model: str, prompt: str, system: str | None, temperature: float) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        try:
            response = self._litellm.completion(
                messages=messages,
                temperature=temperature,
                timeout=self._timeout,
                **self._call_kwargs(model),
            )
        except Exception as exc:
            raise LLMUnavailable(str(exc)) from exc
        return (response.choices[0].message.content or "").strip()

    def generate(self, prompt: str, system: str | None = None, temperature: float = 0.2) -> str:
        return self._complete(self._model, prompt, system, temperature)

    def generate_json(self, prompt: str, system: str | None = None):
        return _extract_json(self.generate(prompt, system=system))
