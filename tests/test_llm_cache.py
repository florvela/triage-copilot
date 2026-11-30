from triage_copilot.llm.cache import CachingLLM


class FakeLLM:
    def __init__(self) -> None:
        self.calls = 0

    def generate(self, prompt, system=None, temperature=0.2):
        self.calls += 1
        return f"answer-{self.calls}"

    def generate_json(self, prompt, system=None):
        self.calls += 1
        return {"n": self.calls}


def test_identical_prompt_is_not_recomputed():
    inner = FakeLLM()
    cache = CachingLLM(inner, ttl=300.0)
    first = cache.generate("same", system="sys")
    second = cache.generate("same", system="sys")
    assert first == second
    assert inner.calls == 1
    assert cache.hits == 1 and cache.misses == 1


def test_different_prompt_recomputes():
    inner = FakeLLM()
    cache = CachingLLM(inner, ttl=300.0)
    cache.generate("a")
    cache.generate("b")
    assert inner.calls == 2


def test_ttl_expiry_recomputes():
    clock = {"t": 0.0}
    inner = FakeLLM()
    cache = CachingLLM(inner, ttl=10.0, now=lambda: clock["t"])
    cache.generate("same")
    clock["t"] = 11.0  # past the TTL
    cache.generate("same")
    assert inner.calls == 2


def test_ttl_zero_disables_cache():
    inner = FakeLLM()
    cache = CachingLLM(inner, ttl=0.0)
    cache.generate("same")
    cache.generate("same")
    assert inner.calls == 2


def test_cache_rate_reported():
    inner = FakeLLM()
    cache = CachingLLM(inner, ttl=300.0)
    cache.generate_json("q")
    cache.generate_json("q")
    assert cache.cache_rate == 0.5
