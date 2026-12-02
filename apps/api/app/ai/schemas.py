from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ..models import AIModelConfig


class AIModelCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str = Field(min_length=1, max_length=32)
    model: str = Field(min_length=1, max_length=128)
    use_type: str = Field(min_length=1, max_length=32)
    display_name: str = Field(min_length=1, max_length=128)
    base_url: str | None = Field(default=None, max_length=255)
    enabled: bool = True
    is_default: bool = False
    settings: dict[str, Any] | None = None
    prompt_append: str | None = Field(default=None, max_length=4000)


class AIModelRead(BaseModel):
    id: int
    provider: str
    model: str
    use_type: str
    display_name: str
    base_url: str | None
    enabled: bool
    is_default: bool
    settings: dict[str, Any] | None
    prompt_append: str | None

    @classmethod
    def from_row(cls, row: AIModelConfig) -> AIModelRead:
        return cls(
            id=row.id,
            provider=row.provider,
            model=row.model,
            use_type=row.use_type,
            display_name=row.display_name,
            base_url=row.base_url,
            enabled=row.enabled,
            is_default=row.is_default,
            settings=row.settings,
            prompt_append=row.prompt_append,
        )


class AIModelList(BaseModel):
    items: list[AIModelRead]
    total: int


class AIModelUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: str | None = Field(default=None, min_length=1, max_length=128)
    base_url: str | None = Field(default=None, max_length=255)
    enabled: bool | None = None
    is_default: bool | None = None
    settings: dict[str, Any] | None = None
    prompt_append: str | None = Field(default=None, max_length=4000)
