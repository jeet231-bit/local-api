"""Real browser plan integration tests.

These tests launch Playwright against live pages to verify
the full executor → extractor pipeline.
"""

import pytest

from src.core.actions.models import AutomationAction, ExtractField
from src.core.browser.executor import BrowserExecutor
from src.core.browser.session import BrowserSessionManager
from src.core.extractor.service import ExtractionService
from src.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(browser_headless=True, planner_provider="mock", _env_file=None)


@pytest.fixture
def executor() -> BrowserExecutor:
    return BrowserExecutor()


@pytest.fixture
def extractor() -> ExtractionService:
    return ExtractionService()


@pytest.mark.asyncio
async def test_open_and_extract_title_from_example_dot_com(
    settings: Settings,
    executor: BrowserExecutor,
    extractor: ExtractionService,
) -> None:
    """Full plan: open example.com → extract title → verify 'Example Domain'."""
    actions = [
        AutomationAction(action="open_url", value="https://example.com"),
        AutomationAction(action="wait", value="500"),
        AutomationAction(action="extract", fields=["title"]),
    ]

    session_mgr = BrowserSessionManager(settings)
    async with session_mgr.page_session("test-1") as page:
        logs = await executor.run_actions(page, actions, "test-1")
        assert len(logs) == 3
        assert all(log.status == "success" for log in logs)
        assert logs[0].action == "open_url"

        fields = [ExtractField(name="title")]
        result = await extractor.extract(page, fields, "test-1")
        assert result["title"] == "Example Domain"


@pytest.mark.asyncio
async def test_extract_with_selector_hint(
    settings: Settings,
    executor: BrowserExecutor,
    extractor: ExtractionService,
) -> None:
    """Extract using an explicit CSS selector from the LLM."""
    actions = [
        AutomationAction(action="open_url", value="https://example.com"),
        AutomationAction(action="extract", fields=[{"name": "heading", "selector": "h1"}]),
    ]

    session_mgr = BrowserSessionManager(settings)
    async with session_mgr.page_session("test-2") as page:
        await executor.run_actions(page, actions, "test-2")
        fields = [ExtractField(name="heading", selector="h1")]
        result = await extractor.extract(page, fields, "test-2")
        assert result["heading"] == "Example Domain"


@pytest.mark.asyncio
async def test_execution_log_contains_duration(
    settings: Settings,
    executor: BrowserExecutor,
) -> None:
    """Verify the execution log includes step numbers and durations."""
    actions = [
        AutomationAction(action="open_url", value="https://example.com"),
        AutomationAction(action="scroll", value="200"),
        AutomationAction(action="extract", fields=["title"]),
    ]

    session_mgr = BrowserSessionManager(settings)
    async with session_mgr.page_session("test-3") as page:
        logs = await executor.run_actions(page, actions, "test-3")

    assert len(logs) == 3
    for log in logs:
        d = log.to_dict()
        assert "step" in d
        assert "duration_ms" in d
        assert d["status"] == "success"
    assert logs[0].step == 1
    assert logs[2].step == 3
