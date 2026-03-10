from urllib.parse import urlparse

from src.core.planner.base import PlannerProvider, PlanningContext


class MockPlannerProvider(PlannerProvider):
    provider_name = "mock"

    async def plan(self, planning_context: PlanningContext) -> list[dict]:
        extract_fields = planning_context.extract_fields or ["title", "price", "rating"]
        if planning_context.start_url:
            search_term = planning_context.task
            return [
                {"action": "open_url", "value": planning_context.start_url},
                {"action": "wait", "value": "1000"},
                {"action": "extract", "fields": extract_fields},
            ]

        domain_hint = "https://www.google.com"
        lowered = planning_context.task.lower()
        if "amazon" in lowered:
            domain_hint = "https://www.amazon.com"
        elif "ebay" in lowered:
            domain_hint = "https://www.ebay.com"
        elif "walmart" in lowered:
            domain_hint = "https://www.walmart.com"

        query = planning_context.task.replace("Get ", "").replace("get ", "")
        return [
            {"action": "open_url", "value": domain_hint},
            {"action": "wait", "value": "1000"},
            {"action": "extract", "fields": extract_fields},
        ]