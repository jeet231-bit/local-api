import pytest

from src.core.actions.models import AutomationAction, ExtractField
from src.core.actions.validator import validate_action_plan
from src.core.errors import ActionValidationError


def test_validate_action_plan_accepts_supported_actions() -> None:
    actions = validate_action_plan(
        [
            {"action": "open_url", "value": "https://example.com"},
            {"action": "extract", "fields": ["title", "price"]},
        ],
        "req-1",
    )

    assert len(actions) == 2
    assert actions[0].action.value == "open_url"
    assert actions[1].fields == [ExtractField(name="title"), ExtractField(name="price")]


def test_extract_fields_accept_structured_objects() -> None:
    actions = validate_action_plan(
        [
            {"action": "extract", "fields": [{"name": "title", "selector": "h1"}, {"name": "price", "selector": ".price"}]},
        ],
        "req-2",
    )

    assert actions[0].fields[0].selector == "h1"
    assert actions[0].fields[1].name == "price"


def test_field_names_helper() -> None:
    action = AutomationAction(action="extract", fields=["title", "price", "rating"])
    assert action.field_names() == ["title", "price", "rating"]


def test_invalid_action_raises() -> None:
    with pytest.raises(ActionValidationError):
        validate_action_plan([{"action": "open_url"}], "req-3")  # missing value