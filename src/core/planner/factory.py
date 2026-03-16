from src.config import Settings
from src.core.planner.base import PlannerProvider
from src.core.planner.providers.mock_provider import MockPlannerProvider
from src.core.planner.providers.openai_provider import OpenAIPlannerProvider


def create_planner_provider(settings: Settings, provider_override: str | None = None) -> PlannerProvider:
    provider_name = (provider_override or settings.planner_provider).lower()
    if provider_name == "openai":
        return OpenAIPlannerProvider(settings)
    return MockPlannerProvider()