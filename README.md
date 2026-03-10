# Local Anything API Platform

Local Anything API Platform is an MVP backend that turns a natural-language task into a structured browser automation flow, executes it with Playwright, and returns structured JSON through FastAPI.

## MVP capabilities

- Accept a task request over HTTP.
- Build a planner prompt for an LLM provider.
- Validate a structured action plan.
- Execute supported browser actions with Playwright.
- Extract requested fields into JSON.
- Return consistent success and error payloads.

## Supported actions

- `open_url`
- `type`
- `click`
- `press_key`
- `scroll`
- `wait`
- `extract`

## Quick start

1. Create a virtual environment and install dependencies.
2. Install Playwright browsers with `playwright install`.
3. Copy `.env.example` to `.env` and fill in values.
4. Run the API with `uvicorn src.main:app --reload`.

## API overview

- `GET /health` returns service health.
- `POST /api/v1/tasks/execute` accepts a natural-language task request.

## Notes

- The default planner provider is `mock` so the app can run locally without an API key.
- Set `PLANNER_PROVIDER=openai` and provide `OPENAI_API_KEY` to use OpenAI planning.
- The extraction module is intentionally generic and heuristic-based for the MVP.

## Major Features (2026 Developments)

- **Intent Parser (OpenAI-powered):**
  - Every user request is first parsed into structured intent (entity type, symbol, exchange, fields, etc.).
  - If required fields are missing, the system asks clarifying questions before proceeding.
- **Clarification Engine:**
  - Returns questions to the user if the intent is incomplete (e.g., missing stock symbol or fields).
- **Knowledge Router & Strategy Selector:**
  - (Planned) Will choose the best execution method (API vs. browser) based on the task type.
- **Manual Selector Override:**
  - UI allows users to specify a CSS selector for critical steps if the LLM-generated selector is unreliable.
- **User-Agent Randomization & Stealth:**
  - Playwright browser sessions randomize user-agent and spoof browser fingerprint to reduce bot detection.
- **Fault-Tolerant Executor:**
  - Non-critical step failures (e.g., click) are logged and skipped, not fatal.
- **Output Validation (Planned):**
  - (Planned) Will validate extracted data for plausibility and retry or clarify if confidence is low.

## Example Pipeline

```
User Request
   ↓
Intent Parser (LLM)
   ↓
Clarification Engine (if needed)
   ↓
Structured Task
   ↓
Strategy Selector (API/browser)
   ↓
Planner
   ↓
Automation
   ↓
Extraction
   ↓
Validation (planned)
   ↓
Response
```

## Frontend

- Simple HTML/JS frontend for submitting tasks, viewing results, and history.
- Supports manual selector override and displays execution logs.

## How to Contribute

- Fork the repo, create a branch, and submit a PR.
- See `src/core/intent/` for intent parsing and clarification logic.
- See `src/core/browser/session.py` for browser stealth logic.

---