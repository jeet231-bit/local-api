from fastapi.responses import JSONResponse

from src.api.schemas.response import ErrorResponse


class AppError(Exception):
    def __init__(self, *, error_type: str, message: str, request_id: str, status_code: int) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.message = message
        self.request_id = request_id
        self.status_code = status_code

    def to_json_response(self) -> JSONResponse:
        payload = ErrorResponse(
            error_type=self.error_type,
            message=self.message,
            request_id=self.request_id,
        )
        return JSONResponse(status_code=self.status_code, content=payload.model_dump())


class PlannerError(AppError):
    pass


class ActionValidationError(AppError):
    pass


class BrowserExecutionError(AppError):
    pass


class ExtractionError(AppError):
    pass