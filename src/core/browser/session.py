from contextlib import asynccontextmanager

from src.config import Settings
from src.core.errors import BrowserExecutionError


class BrowserSessionManager:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    @asynccontextmanager
    async def page_session(self, request_id: str):
        try:
            from playwright.async_api import async_playwright
        except ImportError as exc:
            raise BrowserExecutionError(
                error_type="browser_dependency_error",
                message="The playwright package is not installed.",
                request_id=request_id,
                status_code=500,
            ) from exc

        try:
            import random
            user_agents = [
                # Chrome, Firefox, Edge, Safari (recent realistic UAs)
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:124.0) Gecko/20100101 Firefox/124.0",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.6261.95 Safari/537.36 Edg/122.0.2365.80",
            ]
            ua = random.choice(user_agents)
            async with async_playwright() as playwright:
                browser = await playwright.chromium.launch(headless=self._settings.browser_headless)
                context = await browser.new_context(user_agent=ua)
                # Stealth: remove webdriver, spoof platform, etc.
                await context.add_init_script("""
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    Object.defineProperty(navigator, 'platform', {get: () => 'Win32'});
                    window.chrome = { runtime: {} };
                """)
                page = await context.new_page()
                page.set_default_navigation_timeout(self._settings.browser_navigation_timeout_ms)
                page.set_default_timeout(self._settings.browser_action_timeout_ms)
                yield page
                await context.close()
                await browser.close()
        except BrowserExecutionError:
            raise
        except Exception as exc:
            raise BrowserExecutionError(
                error_type="browser_session_error",
                message=f"Failed to create browser session: {exc}",
                request_id=request_id,
                status_code=500,
            ) from exc