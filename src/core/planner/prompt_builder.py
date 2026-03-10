from src.core.planner.base import PlanningContext


def build_planner_messages(planning_context: PlanningContext) -> list[dict[str, str]]:
    extract_fields = planning_context.extract_fields or ["title", "price", "rating"]
    start_url_hint = planning_context.start_url or "Infer the best starting URL from the task."
    selector_hint = (
        f"Manual selector override: {planning_context.selector_override}\n"
        if planning_context.selector_override else ""
    )
    return [
        {
            "role": "system",
            "content": (
                "You are an automation planner. Return only valid JSON. "
                "Generate a JSON array of automation actions using only these actions: "
                "open_url, type, click, press_key, scroll, wait, extract. "
                "Each action object may contain selector, value, key, fields, timeout_ms. "
                "SELECTOR RULES: "
                "- Never use minified or obfuscated CSS class names (e.g. .s1Q9rs, ._3pLy-c). "
                "- Prefer text-based selectors: text='Submit', [aria-label='Search'], [data-testid='price']. "
                "- Use role selectors when possible: role=link[name='Product'], role=button[name='Search']. "
                "- Use semantic tags and attributes: a[title='Product'], input[name='q']. "
                "If a manual selector override is provided, use it for the main click/search action. "
                "The final action must be extract. Do not include markdown fences or commentary."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Task: {planning_context.task}\n"
                f"Preferred start URL: {start_url_hint}\n"
                f"Fields to extract: {extract_fields}\n"
                f"Additional context: {planning_context.context}\n"
                f"{selector_hint}"
            ),
        },
    ]