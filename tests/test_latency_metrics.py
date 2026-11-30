from app.eval.metrics import latency_summary, percentile
from triage_copilot.llm.metering import MeteredLLM


class FakeLLM:
    def generate(self, prompt, system=None, temperature=0.2):
        return "ok"

    def generate_json(self, prompt, system=None):
        return {}


def test_percentile_basic():
    values = [10, 20, 30, 40, 50]
    assert percentile(values, 50) == 30
    assert percentile(values, 0) == 10
    assert percentile(values, 100) == 50


def test_percentile_empty_and_single():
    assert percentile([], 50) == 0.0
    assert percentile([7.0], 95) == 7.0


def test_latency_summary_keys():
    summary = latency_summary([1, 2, 3, 4])
    assert set(summary) == {"p50", "p95", "p99", "count", "total"}
    assert summary["count"] == 4.0
    assert summary["total"] == 10.0


def test_meter_records_durations_per_stage():
    meter = MeteredLLM(FakeLLM())
    meter.generate_json("plan", stage="planner")
    meter.generate("report", stage="report")
    meter.generate_json("grounding", stage="judge")
    assert meter.stats.calls == 3
    assert len(meter.stats.durations) == 3
    assert set(meter.stats.by_stage) == {"planner", "report", "judge"}
    # Percentiles computable from the recorded per-call latencies.
    summary = latency_summary(meter.stats.durations)
    assert summary["count"] == 3.0
