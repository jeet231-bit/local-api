from abc import ABC, abstractmethod

from pydantic import BaseModel


class PlanningContext(BaseModel):
    task: str
    request_id: str
    start_url: str | None = None
    extract_fields: list[str]
    context: dict[str, object]
    selector_override: str | None = None


class PlannerProvider(ABC):
    provider_name: str

    @abstractmethod
    async def plan(self, planning_context: PlanningContext) -> list[dict]:
        raise NotImplementedError