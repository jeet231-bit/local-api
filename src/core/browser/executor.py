from __future__ import annotations

import time
from typing import Any

from src.core.actions.models import ActionType, AutomationAction
from src.core.errors import BrowserExecutionError


class ActionStepLog:
    """Structured log entry for a single executed action."""

    def __init__(self, step: int, action: str, status: str, duration_ms: int, detail: str | None = None) -> None:
        self.step = step
        self.action = action
        self.status = status
        self.duration_ms = duration_ms
        self.detail = detail

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "step": self.step,
            "action": self.action,
            "status": self.status,
            "duration_ms": self.duration_ms,
        }
        if self.detail:
            d["detail"] = self.detail
        return d


# Actions that abort the whole plan when they fail.
_FATAL_ACTIONS = {ActionType.OPEN_URL}


class BrowserExecutor:
    async def run_actions(self, page: Any, actions: list[AutomationAction], request_id: str) -> list[ActionStepLog]:
        logs: list[ActionStepLog] = []
        for index, action in enumerate(actions):
            logs.append(await self._dispatch(page, action, index, request_id))
        return logs

    async def _dispatch(self, page: Any, action: AutomationAction, index: int, request_id: str) -> ActionStepLog:
        step = index + 1
        started = time.perf_counter()
        try:
            if action.action == ActionType.OPEN_URL:
                await page.goto(action.value, wait_until="domcontentloaded")
            elif action.action == ActionType.TYPE:
                await page.locator(action.selector).fill(action.value or "")
            elif action.action == ActionType.CLICK:
                await page.locator(action.selector).click()
            elif action.action == ActionType.PRESS_KEY:
                await page.keyboard.press(action.key or "Enter")
            elif action.action == ActionType.SCROLL:
                scroll_value = action.value or "800"
                await page.evaluate("value => window.scrollBy(0, Number(value))", scroll_value)
            elif action.action == ActionType.WAIT:
                wait_ms = int(action.value or action.timeout_ms or 1000)
                await page.wait_for_timeout(wait_ms)
            elif action.action == ActionType.EXTRACT:
                pass  # handled by the extraction service after all actions

            elapsed = int((time.perf_counter() - started) * 1000)
            return ActionStepLog(step=step, action=action.action.value, status="success", duration_ms=elapsed)
        except Exception as exc:
            elapsed = int((time.perf_counter() - started) * 1000)
            # Fatal actions (open_url) abort the plan; others are skipped.
            if action.action in _FATAL_ACTIONS:
                raise BrowserExecutionError(
                    error_type="browser_action_error",
                    message=f"Step {step} ({action.action.value}) failed: {exc}",
                    request_id=request_id,
                    status_code=502,
                ) from exc
            return ActionStepLog(
                step=step, action=action.action.value, status="skipped",
                duration_ms=elapsed, detail=str(exc),
            )