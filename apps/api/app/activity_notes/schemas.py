from __future__ import annotations

from datetime import datetime

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from ..models import ActivityNote


class NoteCreate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)
    kind: Literal["intention", "feedback"] = "intention"

    @field_validator("content")
    @classmethod
    def content_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("La nota no puede estar vacía.")
        return value


class NoteUpdate(BaseModel):
    content: str = Field(min_length=1, max_length=5000)

    @field_validator("content")
    @classmethod
    def content_not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("La nota no puede estar vacía.")
        return value


class NoteRead(BaseModel):
    id: int
    activity_id: int
    kind: str
    content: str
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_row(cls, row: ActivityNote) -> NoteRead:
        return cls(
            id=row.id,
            activity_id=row.activity_id,
            kind=row.kind or "intention",
            content=row.content,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )


class NoteList(BaseModel):
    items: list[NoteRead]
    total: int
