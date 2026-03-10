from typing import Any, Dict
from src.config import Settings

class IntentParser:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def parse(self, user_input: str) -> Dict[str, Any]:
        """
        Use OpenAI to extract structured intent from user input.
        Returns a dict with keys like entity_type, symbol, exchange, fields, etc.
        """
        try:
            from openai import AsyncOpenAI
        except ImportError as exc:
            raise RuntimeError("openai package not installed") from exc
        client = AsyncOpenAI(api_key=self.settings.openai_api_key)
        prompt = (
            "Extract the structured intent from the following user request. "
            "Output only JSON.\n"
            "Example: {entity_type: 'stock', symbol: 'RELIANCE', exchange: 'NSE', fields: ['price','change']}\n"
            f"User request: {user_input}"
        )
        response = await client.chat.completions.create(
            model=self.settings.openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            timeout=self.settings.request_timeout_ms / 1000,
        )
        import json
        content = response.choices[0].message.content or "{}"
        return json.loads(content)
