from enum import StrEnum

from pydantic import BaseModel, Field, field_validator, model_validator


class ActionType(StrEnum):
    OPEN_URL = "open_url"
    TYPE = "type"
    CLICK = "click"
    PRESS_KEY = "press_key"
    SCROLL = "scroll"
    WAIT = "wait"
    EXTRACT = "extract"


class ExtractField(BaseModel):
    """A field to extract — optionally with a CSS selector hint from the LLM."""
    name: str
    selector: str | None = None


class AutomationAction(BaseModel):
    action: ActionType
    selector: str | None = None
    value: str | None = None
    key: str | None = None
    fields: list[ExtractField] = Field(default_factory=list)
    timeout_ms: int | None = Field(default=None, ge=0)

    @field_validator("fields", mode="before")
    @classmethod
    def normalize_fields(cls, v: list) -> list:
        """Accept both plain strings and {name, selector} objects."""
        out: list = []
        for item in v:
            if isinstance(item, str):
                out.append({"name": item})
            else:
                out.append(item)
        return out

    @model_validator(mode="after")
    def validate_required_fields(self) -> "AutomationAction":
        if self.action == ActionType.OPEN_URL and not self.value:
            raise ValueError("open_url requires value")
        if self.action in {ActionType.TYPE, ActionType.CLICK} and not self.selector:
            raise ValueError(f"{self.action.value} requires selector")
        if self.action == ActionType.TYPE and not self.value:
            raise ValueError("type requires value")
        if self.action == ActionType.PRESS_KEY and not self.key:
            raise ValueError("press_key requires key")
        if self.action == ActionType.EXTRACT and not self.fields:
            raise ValueError("extract requires fields")
        return self

    def field_names(self) -> list[str]:
        return [f.name for f in self.fields]