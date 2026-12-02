from app.api.main import _dependency_status


class _Store:
    def __init__(self, chunks):
        self.chunks = chunks


def test_all_dependencies_ready():
    state = {
        "store": _Store([1, 2, 3]),
        "reranker": object(),
        "llm": object(),
        "guard": object(),
        "tools": object(),
    }
    deps = _dependency_status(state)
    assert all(deps.values())


def test_missing_dependency_detected():
    deps = _dependency_status({"store": _Store([]), "reranker": None})
    assert deps["index"] is False  # no chunks loaded
    assert deps["reranker"] is False
    assert deps["llm"] is False
