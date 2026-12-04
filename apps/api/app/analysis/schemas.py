from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from ..models import ActivityAnalysis


class AnalysisCreate(BaseModel):
    indication: str | None = Field(default=None, max_length=1000)


class AnalysisRead(BaseModel):
    id: int
    activity_id: int
    provider: str
    model: str
    status: str
    content: str | None
    error: str | None
    input_tokens: int | None
    output_tokens: int | None
    created_at: datetime

    @classmethod
    def from_row(cls, row: ActivityAnalysis) -> AnalysisRead:
        return cls(
            id=row.id,
            activity_id=row.activity_id,
            provider=row.provider,
            model=row.model,
            status=row.status,
            content=row.content,
            error=row.error,
            input_tokens=row.input_tokens,
            output_tokens=row.output_tokens,
            created_at=row.created_at,
        )
