from triage_copilot.llm.metering import MeteredLLM


class FakeLLM:
    def __init__(self) -> None:
        self.generate_calls = 0
        self.json_calls = 0

    def generate(self, prompt, system=None, temperature=0.2):
        self.generate_calls += 1
        return "ok"

    def generate_json(self, prompt, system=None):
        self.json_calls += 1
        return {"ok": True}


def test_meter_counts_each_call():
    inner = FakeLLM()
    meter = MeteredLLM(inner)
    # Mirror a full run: planner + judge + remediator (json) and report + closure (text).
    meter.generate_json("plan")
    meter.generate("report")
    meter.generate_json("grounding")
    meter.generate_json("remediate")
    meter.generate("closure")
    assert meter.stats.calls == 5
    assert inner.generate_calls == 2
    assert inner.json_calls == 3
    assert meter.stats.total_ms >= 0.0


def test_meter_counts_call_even_on_error():
    class Boom:
        def generate(self, prompt, system=None, temperature=0.2):
            raise RuntimeError("down")

        def generate_json(self, prompt, system=None):
            raise RuntimeError("down")

    meter = MeteredLLM(Boom())
    try:
        meter.generate("x")
    except RuntimeError:
        pass
    assert meter.stats.calls == 1
