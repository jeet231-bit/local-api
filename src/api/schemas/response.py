from typing import Any

from pydantic import BaseModel, Field


class ExecutionMetadata(BaseModel):
    request_id: str
    planner_provider: str
    action_count: int = Field(ge=0)
    duration_ms: int = Field(ge=0)
    execution_log: list[dict[str, Any]] = Field(default_factory=list)


class TaskExecutionResponse(BaseModel):
    status: str = Field(default="success")
    data: dict[str, Any]
    metadata: ExecutionMetadata


class ErrorResponse(BaseModel):
    status: str = Field(default="error")
    error_type: str
    message: str
    request_id: str