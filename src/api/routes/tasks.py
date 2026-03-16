from fastapi import APIRouter, Request, status
from fastapi.responses import JSONResponse

from src.api.schemas.request import TaskExecutionRequest
from src.api.schemas.response import TaskExecutionResponse
from src.core.storage import get_output, list_outputs

router = APIRouter(prefix="/api/v1/tasks", tags=["tasks"])


@router.post("/execute", response_model=TaskExecutionResponse, status_code=status.HTTP_200_OK)
async def execute_task(request: Request, payload: TaskExecutionRequest) -> TaskExecutionResponse:
    orchestrator = request.app.state.orchestrator
    return await orchestrator.execute(payload)


@router.get("/history")
async def task_history(limit: int = 50) -> list[dict]:
    return list_outputs(limit=limit)


@router.get("/history/{request_id}")
async def task_detail(request_id: str) -> JSONResponse:
    record = get_output(request_id)
    if record is None:
        return JSONResponse(status_code=404, content={"error": "not found"})
    return JSONResponse(content=record)