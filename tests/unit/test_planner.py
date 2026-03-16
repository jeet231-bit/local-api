import pytest

from src.core.planner.base import PlanningContext
from src.core.planner.providers.mock_provider import MockPlannerProvider


@pytest.mark.asyncio
async def test_mock_planner_returns_extract_action() -> None:
    provider = MockPlannerProvider()
    actions = await provider.plan(
        PlanningContext(
            task="Get the price and rating of Sony headphones from Amazon.",
            request_id="req-1",
            start_url="https://www.amazon.com",
            extract_fields=["title", "price", "rating"],
            context={},
        )
    )

    assert actions[-1]["action"] == "extract"
    assert actions[-1]["fields"] == ["title", "price", "rating"]