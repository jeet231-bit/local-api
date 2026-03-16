from __future__ import annotations

import re
from typing import Any

from src.core.actions.models import ExtractField
from src.core.errors import ExtractionError


# ── heuristic patterns ───────────────────────────────

PRICE_PATTERNS = [
    re.compile(r"([$€£¥₹])\s?([0-9]{1,3}(?:[,.]?[0-9]{3})*(?:[.,][0-9]{1,2})?)"),
    re.compile(r"([0-9]{1,3}(?:[,.]?[0-9]{3})*(?:[.,][0-9]{1,2})?)\s?(USD|EUR|GBP|INR)", re.IGNORECASE),
]

RATING_PATTERNS = [
    re.compile(r"([0-5](?:\.[0-9])?)\s*(?:out of 5|/5|stars?)", re.IGNORECASE),
    re.compile(r"rating[:\s]*([0-5](?:\.[0-9])?)", re.IGNORECASE),
]

# map of well-known field names → extraction strategies
_FIELD_STRATEGIES: dict[str, str] = {
    "title": "title",
    "name": "title",
    "product_name": "title",
    "price": "price",
    "cost": "price",
    "rating": "rating",
    "stars": "rating",
    "score": "rating",
    "description": "description",
    "summary": "description",
}


class ExtractionService:
    """Field-aware extraction engine.

    For each field the extraction order is:
    1. LLM-provided CSS selector (if present in the ExtractField).
    2. Well-known strategy (title / price / rating / description).
    3. Generic text-match heuristic.
    """

    async def extract(
        self,
        page: Any,
        fields: list[ExtractField],
        request_id: str,
    ) -> dict[str, Any]:
        try:
            page_title = await page.title()
            body_text = await page.locator("body").inner_text()
        except Exception as exc:
            raise ExtractionError(
                error_type="extraction_page_error",
                message=f"Failed to inspect page for extraction: {exc}",
                request_id=request_id,
                status_code=502,
            ) from exc

        result: dict[str, Any] = {}
        for field in fields:
            # 1 — try explicit selector first
            if field.selector:
                value = await self._extract_by_selector(page, field.selector)
                if value is not None:
                    result[field.name] = value
                    continue

            # 2 — try well-known strategy
            strategy = _FIELD_STRATEGIES.get(field.name.lower())
            if strategy == "title":
                result[field.name] = await self._extract_title(page, page_title)
            elif strategy == "price":
                result[field.name] = self._extract_price(body_text)
            elif strategy == "rating":
                result[field.name] = self._extract_rating(body_text)
            elif strategy == "description":
                result[field.name] = await self._extract_description(page, body_text)
            else:
                # 3 — generic fallback
                result[field.name] = self._extract_generic(body_text, field.name)

        return result

    # ── selector-based ───────────────────────────────

    async def _extract_by_selector(self, page: Any, selector: str) -> str | None:
        locator = page.locator(selector)
        if await locator.count() == 0:
            return None
        text = await locator.first.inner_text()
        return text.strip() or None

    # ── title strategy ───────────────────────────────

    async def _extract_title(self, page: Any, page_title: str) -> str | None:
        # priority: h1 → og:title → <title>
        h1 = await self._safe_text(page, "h1")
        if h1:
            return h1
        og = await self._safe_attr(page, 'meta[property="og:title"]', "content")
        if og:
            return og
        return page_title or None

    # ── price strategy ───────────────────────────────

    def _extract_price(self, text: str) -> int | float | None:
        for pattern in PRICE_PATTERNS:
            match = pattern.search(text)
            if match:
                # group(2) for first pattern, group(1) for second
                raw = match.group(2) if match.lastindex and match.lastindex >= 2 else match.group(1)
                return self._parse_number(raw)
        return None

    # ── rating strategy ──────────────────────────────

    def _extract_rating(self, text: str) -> float | None:
        for pattern in RATING_PATTERNS:
            match = pattern.search(text)
            if match:
                return float(match.group(1))
        return None

    # ── description strategy ─────────────────────────

    async def _extract_description(self, page: Any, body_text: str) -> str | None:
        # meta description → og:description → first <p> with enough text
        meta = await self._safe_attr(page, 'meta[name="description"]', "content")
        if meta:
            return meta
        og = await self._safe_attr(page, 'meta[property="og:description"]', "content")
        if og:
            return og
        paragraphs = page.locator("p")
        count = await paragraphs.count()
        for i in range(min(count, 5)):
            text = (await paragraphs.nth(i).inner_text()).strip()
            if len(text) > 40:
                return text
        return None

    # ── generic fallback ─────────────────────────────

    def _extract_generic(self, text: str, field_name: str) -> str | None:
        pattern = re.compile(rf"{re.escape(field_name)}\s*[:\-]\s*(.+)", re.IGNORECASE)
        match = pattern.search(text)
        if not match:
            return None
        return match.group(1).splitlines()[0].strip()

    # ── helpers ──────────────────────────────────────

    async def _safe_text(self, page: Any, selector: str) -> str | None:
        locator = page.locator(selector)
        if await locator.count() == 0:
            return None
        value = await locator.first.inner_text()
        return value.strip() or None

    async def _safe_attr(self, page: Any, selector: str, attr: str) -> str | None:
        locator = page.locator(selector)
        if await locator.count() == 0:
            return None
        value = await locator.first.get_attribute(attr)
        if value:
            return value.strip() or None
        return None

    @staticmethod
    def _parse_number(raw: str) -> int | float | None:
        cleaned = raw.replace(",", "").strip()
        try:
            number = float(cleaned)
        except ValueError:
            return None
        return int(number) if number.is_integer() else number