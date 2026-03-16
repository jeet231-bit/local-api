"""Planner output repair layer.

Sits between the raw planner output and the action validator.
Fixes common LLM issues: unsupported action names, missing required
fields, malformed structure.  When a single action is unrecoverable
it is dropped (with a warning log) rather than failing the entire plan.
"""

from __future__ import annotations

from copy import deepcopy

from src.core.actions.models import ActionType
from src.core.logging import get_logger

logger = get_logger(__name__)

_SUPPORTED_ACTIONS = {a.value for a in ActionType}

_ACTION_ALIASES: dict[str, str] = {
    "goto": "open_url",
    "navigate": "open_url",
    "open": "open_url",
    "fill": "type",
    "input": "type",
    "enter": "press_key",
    "press": "press_key",
    "scroll_down": "scroll",
    "sleep": "wait",
    "pause": "wait",
    "get": "extract",
    "scrape": "extract",
    "read": "extract",
}


def repair_plan(raw_actions: list[dict], request_id: str) -> list[dict]:
    """Return a best-effort cleaned copy of *raw_actions*.

    Repairs applied (in order):
    1. Normalise action aliases (``goto`` → ``open_url``, etc.)
    2. Strip markdown fences / wrapper objects the LLM sometimes adds.
    3. Drop actions with unrecognised types after alias resolution.
    4. Inject missing ``fields`` into trailing ``extract`` if absent.
    5. Ensure the plan ends with an ``extract`` action.
    """

    actions = _unwrap(raw_actions)
    repaired: list[dict] = []

    for idx, raw in enumerate(actions):
        raw = deepcopy(raw)
        action_name = str(raw.get("action", "")).lower().strip()

        # 1 — resolve aliases
        action_name = _ACTION_ALIASES.get(action_name, action_name)
        raw["action"] = action_name

        # 2 — drop unknown actions
        if action_name not in _SUPPORTED_ACTIONS:
            logger.warning("repair: dropping unsupported action %r at index %s [%s]", action_name, idx, request_id)
            continue

        # 3 — basic field fixes
        raw = _fix_fields(raw, action_name)

        repaired.append(raw)

    # 4 — guarantee trailing extract
    if not repaired or repaired[-1].get("action") != "extract":
        repaired.append({"action": "extract", "fields": ["title"]})
        logger.warning("repair: appended missing trailing extract action [%s]", request_id)

    return repaired


# ── helpers ──────────────────────────────────────────


def _looks_like_url(s: str) -> bool:
    """Rough check so we only steal selector when it's clearly a URL."""
    return s.startswith(("http://", "https://", "www."))


def _unwrap(data: list | dict) -> list[dict]:
    """Handle LLMs that wrap actions inside ``{\"actions\": [...]}``."""
    if isinstance(data, dict):
        if "actions" in data and isinstance(data["actions"], list):
            return data["actions"]
        return [data]
    return list(data)


def _fix_fields(raw: dict, action_name: str) -> dict:
    # open_url: promote 'url' or 'selector' key to 'value'
    if action_name == "open_url" and not raw.get("value"):
        if raw.get("url"):
            raw["value"] = raw.pop("url")
        elif raw.get("selector") and _looks_like_url(raw["selector"]):
            raw["value"] = raw.pop("selector")

    # type: promote 'text' key to 'value'
    if action_name == "type" and not raw.get("value") and raw.get("text"):
        raw["value"] = raw.pop("text")

    # press_key: promote 'value' to 'key' if key missing
    if action_name == "press_key" and not raw.get("key") and raw.get("value"):
        raw["key"] = raw.pop("value")

    # extract: ensure fields is a list
    if action_name == "extract":
        fields = raw.get("fields")
        if not fields:
            raw["fields"] = ["title"]
        elif isinstance(fields, str):
            raw["fields"] = [fields]

    return raw
