from typing import Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class TaskExecutionRequest(BaseModel):
    task: str = Field(min_length=5, description="Natural-language web task to automate.")
    start_url: HttpUrl | None = Field(default=None, description="Optional initial URL to anchor planning.")
    extract_fields: list[str] = Field(default_factory=list, description="Requested fields to extract from the final page.")
    planner_provider: str | None = Field(default=None, description="Optional per-request provider override.")
    context: dict[str, Any] = Field(default_factory=dict, description="Optional structured context passed to the planner.")
    selector_override: str | None = Field(default=None, description="Optional manual selector override for main click action.")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "task": "Get the price and rating of Sony headphones from Amazon.",
            "start_url": "https://www.amazon.com",
            "extract_fields": ["title", "price", "rating"],
            "selector_override": "a[href*='sony']"
        }
    })