from triage_copilot.config import QueryTransform
from triage_copilot.llm.client import LLMUnavailable
from triage_copilot.rag.query_transform import QueryTransformer


class _StubLLM:
    def __init__(self, text="", json_data=None):
        self._text = text
        self._json = json_data or {}
        self.generate_calls = 0
        self.json_calls = 0

    def generate(self, prompt, system=None, temperature=0.2):
        self.generate_calls += 1
        return self._text

    def generate_json(self, prompt, system=None):
        self.json_calls += 1
        return self._json


def test_all_flags_off_returns_query_verbatim():
    t = QueryTransformer(QueryTransform(), _StubLLM(text="rewritten"))
    assert t.expand("original query") == ["original query"]


def test_no_llm_returns_query_verbatim():
    t = QueryTransformer(QueryTransform(rewrite=True, hyde=True), llm=None)
    assert t.expand("original query") == ["original query"]


def test_rewrite_replaces_original():
    llm = _StubLLM(text="brute force rdp lateral movement\nsecond line")
    t = QueryTransformer(QueryTransform(rewrite=True), llm)
    assert t.expand("was this suspicious?") == ["brute force rdp lateral movement"]


def test_decompose_adds_subqueries_capped():
    llm = _StubLLM(json_data={"subqueries": ["q1", "q2", "q3", "q4"]})
    t = QueryTransformer(QueryTransform(decompose=True, max_subqueries=2), llm)
    assert t.expand("complex") == ["complex", "q1", "q2"]


def test_hyde_appends_hypothetical_doc():
    llm = _StubLLM(text="The runbook says isolate the host.")
    t = QueryTransformer(QueryTransform(hyde=True), llm)
    assert t.expand("how to respond?") == [
        "how to respond?",
        "The runbook says isolate the host.",
    ]


def test_combined_transforms_dedup():
    llm = _StubLLM(text="rewritten", json_data={"subqueries": ["rewritten", "extra"]})
    t = QueryTransformer(QueryTransform(rewrite=True, decompose=True), llm)
    # rewrite replaces original with "rewritten"; decompose's duplicate is dropped.
    assert t.expand("q") == ["rewritten", "extra"]


class _BrokenLLM:
    def generate(self, prompt, system=None, temperature=0.2):
        raise LLMUnavailable("down")

    def generate_json(self, prompt, system=None):
        raise LLMUnavailable("down")


def test_llm_failure_degrades_to_original_query():
    t = QueryTransformer(QueryTransform(rewrite=True, decompose=True, hyde=True), _BrokenLLM())
    assert t.expand("q") == ["q"]
