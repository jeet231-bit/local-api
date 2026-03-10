from fastapi import APIRouter, Request

router = APIRouter(tags=["system"])


@router.get("/health")
async def health(request: Request) -> dict[str, str | bool]:
    settings = request.app.state.settings
    return {
        "status": "ok",
        "environment": settings.app_env,
        "planner_provider": settings.planner_provider,
        "browser_headless": settings.browser_headless,
    }