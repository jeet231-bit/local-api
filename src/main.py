from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.api.routes.health import router as health_router
from src.api.routes.tasks import router as tasks_router
from src.api.schemas.response import ErrorResponse
from src.config import Settings, get_settings
from src.core.errors import AppError
from src.core.orchestrator import build_orchestrator

_STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    orchestrator = app.state.orchestrator
    yield
    await orchestrator.shutdown()


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    app = FastAPI(title=app_settings.app_name, version="0.1.0", lifespan=lifespan)
    app.state.settings = app_settings
    app.state.orchestrator = build_orchestrator(app_settings)
    app.include_router(health_router)
    app.include_router(tasks_router)

    @app.exception_handler(AppError)
    async def app_error_handler(_, exc: AppError):
        return exc.to_json_response()

    # Serve frontend
    @app.get("/", include_in_schema=False)
    async def index():
        return FileResponse(_STATIC_DIR / "index.html")

    if _STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

    return app


app = create_app()