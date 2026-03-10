from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = Field(default="Local Anything API Platform", alias="APP_NAME")
    app_env: str = Field(default="development", alias="APP_ENV")
    app_host: str = Field(default="127.0.0.1", alias="APP_HOST")
    app_port: int = Field(default=8000, alias="APP_PORT")
    app_log_level: str = Field(default="INFO", alias="APP_LOG_LEVEL")
    planner_provider: str = Field(default="mock", alias="PLANNER_PROVIDER")
    openai_model: str = Field(default="gpt-4o-mini", validation_alias="MODEL_NAME", alias="OPENAI_MODEL")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    browser_headless: bool = Field(default=True, validation_alias="HEADLESS", alias="BROWSER_HEADLESS")
    browser_navigation_timeout_ms: int = Field(default=30000, validation_alias="BROWSER_TIMEOUT", alias="BROWSER_NAVIGATION_TIMEOUT_MS")
    browser_action_timeout_ms: int = Field(default=8000, alias="BROWSER_ACTION_TIMEOUT_MS")
    request_timeout_ms: int = Field(default=45000, alias="REQUEST_TIMEOUT_MS")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False, populate_by_name=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()