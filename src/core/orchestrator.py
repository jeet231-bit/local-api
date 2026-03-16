from __future__ import annotations

import time
from uuid import uuid4

from src.api.schemas.request import TaskExecutionRequest
from src.api.schemas.response import ExecutionMetadata, TaskExecutionResponse
from src.config import Settings
from src.core.actions.models import ActionType, ExtractField
from src.core.actions.validator import validate_action_plan
from src.core.browser.executor import BrowserExecutor
from src.core.browser.session import BrowserSessionManager
from src.core.extractor.service import ExtractionService
from src.core.logging import configure_logging, get_logger
from src.core.planner.base import PlanningContext
from src.core.planner.factory import create_planner_provider
from src.core.planner.repair import repair_plan


class TaskOrchestrator:
    def __init__(
        self,
        settings: Settings,
        browser_session_manager: BrowserSessionManager,
        browser_executor: BrowserExecutor,
        extraction_service: ExtractionService,
    ) -> None:
        self._settings = settings
        self._browser_session_manager = browser_session_manager
        self._browser_executor = browser_executor
        self._extraction_service = extraction_service
        configure_logging(settings.app_log_level)
        self._logger = get_logger(__name__)

    async def execute(self, payload: TaskExecutionRequest) -> TaskExecutionResponse:
        request_id = str(uuid4())
        started_at = time.perf_counter()

        # --- Intent Parsing ---
        from src.core.intent.parser import IntentParser
        from src.core.intent.clarify import clarification_questions
        intent_parser = IntentParser(self._settings)
        intent = await intent_parser.parse(payload.task)
        questions = clarification_questions(intent)
        if questions:
            # Return a special response for clarification (could use a new schema if desired)
            return TaskExecutionResponse(
                data={"clarification_required": True, "questions": questions, "intent": intent},
                metadata=ExecutionMetadata(
                    request_id=request_id,
                    planner_provider="intent_parser",
                    action_count=0,
                    duration_ms=int((time.perf_counter() - started_at) * 1000),
                    execution_log=[],
                ),
            )

        # --- Continue as before, but use parsed intent fields if present ---
        planner = create_planner_provider(self._settings, payload.planner_provider)
        planning_context = PlanningContext(
            task=payload.task,
            request_id=request_id,
            start_url=intent.get("start_url") or str(payload.start_url) if payload.start_url else None,
            extract_fields=intent.get("fields") or payload.extract_fields,
            context=payload.context,
            selector_override=payload.selector_override,
        )

        # planner → repair → validate
        raw_actions = await planner.plan(planning_context)
        repaired_actions = repair_plan(raw_actions, request_id)
        actions = validate_action_plan(repaired_actions, request_id)

        # resolve which fields to extract
        extract_fields = self._resolve_extract_fields(intent.get("fields") or payload.extract_fields, actions)

        async with self._browser_session_manager.page_session(request_id) as page:
            execution_log = await self._browser_executor.run_actions(page, actions, request_id)
            extracted_data = await self._extraction_service.extract(page, extract_fields, request_id)

        duration_ms = int((time.perf_counter() - started_at) * 1000)
        self._logger.info(
            "task_complete request_id=%s provider=%s action_count=%s duration_ms=%s",
            request_id,
            planner.provider_name,
            len(actions),
            duration_ms,
        )
        response = TaskExecutionResponse(
            data=extracted_data,
            metadata=ExecutionMetadata(
                request_id=request_id,
                planner_provider=planner.provider_name,
                action_count=len(actions),
                duration_ms=duration_ms,
                execution_log=[step.to_dict() for step in execution_log],
            ),
        )

        # persist output
        from src.core.storage import save_output
        save_output(
            request_id=request_id,
            task=payload.task,
            status=response.status,
            data=response.data,
            metadata=response.metadata.model_dump(),
        )

        return response

    async def shutdown(self) -> None:
        return None

    @staticmethod
    def _resolve_extract_fields(
        request_fields: list[str],
        actions: list,
    ) -> list[ExtractField]:
        """Build ExtractField list from the request or from the final extract action."""
        # prefer explicit request-level fields
        if request_fields:
            return [ExtractField(name=f) for f in request_fields]
        # fall back to what the planner put in the extract action
        for action in reversed(actions):
            if action.action == ActionType.EXTRACT and action.fields:
                return action.fields
        return [ExtractField(name="title")]


def build_orchestrator(settings: Settings) -> TaskOrchestrator:
    return TaskOrchestrator(
        settings=settings,
        browser_session_manager=BrowserSessionManager(settings),
        browser_executor=BrowserExecutor(),
        extraction_service=ExtractionService(),
    )