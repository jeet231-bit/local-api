import json

from src.config import Settings
from src.core.errors import PlannerError
from src.core.planner.base import PlannerProvider, PlanningContext
from src.core.planner.prompt_builder import build_planner_messages


class OpenAIPlannerProvider(PlannerProvider):
    provider_name = "openai"

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def plan(self, planning_context: PlanningContext) -> list[dict]:
        if not self._settings.openai_api_key:
            raise PlannerError(
                error_type="planner_configuration_error",
                message="OPENAI_API_KEY is required when PLANNER_PROVIDER=openai.",
                request_id=planning_context.request_id,
                status_code=500,
            )

        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise PlannerError(
                error_type="planner_dependency_error",
                message="The openai package is not installed.",
                request_id=planning_context.request_id,
                status_code=500,
            ) from exc

        client = AsyncOpenAI(api_key=self._settings.openai_api_key)
        messages = build_planner_messages(planning_context)

        try:
            response = await client.chat.completions.create(
                model=self._settings.openai_model,
                messages=messages,
                response_format={"type": "json_object"},
                timeout=self._settings.request_timeout_ms / 1000,
            )
        except Exception as exc:
            raise PlannerError(
                error_type="planner_request_error",
                message=f"Planner request failed: {exc}",
                request_id=planning_context.request_id,
                status_code=502,
            ) from exc

        content = response.choices[0].message.content or "[]"
        try:
            payload = json.loads(content)
        except json.JSONDecodeError as exc:
            raise PlannerError(
                error_type="planner_parse_error",
                message="Planner returned invalid JSON.",
                request_id=planning_context.request_id,
                status_code=502,
            ) from exc

        # Return whatever was parsed — the repair layer will normalise it.
        if isinstance(payload, list):
            return payload
        if isinstance(payload, dict):
            # Try common wrapper keys the LLM might use
            for key in ("actions", "steps", "plan", "automation"):
                if isinstance(payload.get(key), list):
                    return payload[key]
            # Single-action dict → wrap it
            if "action" in payload:
                return [payload]
            # Fallback: dict with exactly one value that is a list of dicts with 'action'
            if len(payload) == 1:
                v = next(iter(payload.values()))
                if isinstance(v, list) and all(isinstance(x, dict) and "action" in x for x in v):
                    return v
            # Log the unexpected dict for debugging
            import logging
            logging.warning(f"Planner returned unexpected dict: {payload}")
            snippet = str(payload)
            if len(snippet) > 200:
                snippet = snippet[:200] + "..."
            raise PlannerError(
                error_type="planner_parse_error",
                message=f"Planner returned unexpected dict: {snippet}",
                request_id=planning_context.request_id,
                status_code=502,
            )
        raise PlannerError(
            error_type="planner_parse_error",
            message=f"Planner returned unexpected structure: {type(payload).__name__}",
            request_id=planning_context.request_id,
            status_code=502,
        )