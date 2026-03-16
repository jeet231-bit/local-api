from pydantic import ValidationError

from src.core.actions.models import AutomationAction
from src.core.errors import ActionValidationError


def validate_action_plan(raw_actions: list[dict], request_id: str) -> list[AutomationAction]:
    validated_actions: list[AutomationAction] = []
    try:
        for raw_action in raw_actions:
            validated_actions.append(AutomationAction.model_validate(raw_action))
    except ValidationError as exc:
        raise ActionValidationError(
            error_type="invalid_action_plan",
            message=str(exc),
            request_id=request_id,
            status_code=400,
        ) from exc
    return validated_actions