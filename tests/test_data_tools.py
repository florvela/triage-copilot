import pytest
from pydantic import ValidationError

from app.adapters.local.data_tools import build_data_registry


def test_data_tools_are_read_only():
    registry = build_data_registry()
    for tool in registry.all():
        assert tool.read_only is True
        assert tool.destructive is False


def test_valid_input_returns_structured_result():
    tool = build_data_registry().get("host_status")
    result = tool.run({"host_id": "web-01"})
    assert result["host_id"] == "web-01"
    assert set(result) >= {"online", "isolated", "risk_score"}


def test_invalid_input_rejected_before_source():
    tool = build_data_registry().get("host_status")
    with pytest.raises(ValidationError):
        tool.run({})  # missing required host_id


def test_parameters_expose_json_schema_object():
    tool = build_data_registry().get("ip_reputation")
    assert tool.parameters["type"] == "object"
    assert "ip" in tool.parameters["properties"]
