from src.core.planner.repair import repair_plan


def test_repair_resolves_aliases() -> None:
    raw = [
        {"action": "goto", "url": "https://example.com"},
        {"action": "fill", "selector": "#q", "text": "hello"},
        {"action": "enter", "value": "Enter"},
        {"action": "scrape", "fields": ["title"]},
    ]
    repaired = repair_plan(raw, "req-1")

    assert repaired[0]["action"] == "open_url"
    assert repaired[0]["value"] == "https://example.com"
    assert repaired[1]["action"] == "type"
    assert repaired[1]["value"] == "hello"
    assert repaired[2]["action"] == "press_key"
    assert repaired[2]["key"] == "Enter"
    assert repaired[3]["action"] == "extract"


def test_repair_drops_unknown_actions() -> None:
    raw = [
        {"action": "open_url", "value": "https://example.com"},
        {"action": "hover_sparkle", "selector": ".x"},
        {"action": "extract", "fields": ["title"]},
    ]
    repaired = repair_plan(raw, "req-2")

    assert len(repaired) == 2
    assert repaired[0]["action"] == "open_url"
    assert repaired[1]["action"] == "extract"


def test_repair_appends_extract_if_missing() -> None:
    raw = [
        {"action": "open_url", "value": "https://example.com"},
    ]
    repaired = repair_plan(raw, "req-3")

    assert repaired[-1]["action"] == "extract"
    assert repaired[-1]["fields"] == ["title"]


def test_repair_handles_wrapper_object() -> None:
    # Some LLMs return {"actions": [...]} instead of [...]
    raw = {"actions": [
        {"action": "open_url", "value": "https://example.com"},
        {"action": "extract", "fields": ["title"]},
    ]}
    repaired = repair_plan(raw, "req-4")

    assert len(repaired) == 2
    assert repaired[0]["action"] == "open_url"


def test_repair_promotes_url_key() -> None:
    raw = [{"action": "open_url", "url": "https://example.com"}, {"action": "extract", "fields": ["title"]}]
    repaired = repair_plan(raw, "req-5")
    assert repaired[0]["value"] == "https://example.com"


def test_repair_promotes_selector_to_value_for_open_url() -> None:
    """LLMs sometimes put the URL in 'selector' instead of 'value'."""
    raw = [{"action": "open_url", "selector": "https://amazon.com/search?q=crompton+AC"}]
    repaired = repair_plan(raw, "req-6")
    open_action = repaired[0]
    assert open_action["value"] == "https://amazon.com/search?q=crompton+AC"
    assert "selector" not in open_action
