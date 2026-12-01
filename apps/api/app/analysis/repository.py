from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import ActivityAnalysis


class AnalysisRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(
        self,
        *,
        activity_id: int,
        model_config_id: int | None,
        provider: str,
        model: str,
        status: str,
        prompt: str,
        content: str | None,
        error: str | None,
        input_tokens: int | None,
        output_tokens: int | None,
    ) -> ActivityAnalysis:
        row = ActivityAnalysis(
            activity_id=activity_id,
            model_config_id=model_config_id,
            provider=provider,
            model=model,
            status=status,
            prompt=prompt,
            content=content,
            error=error,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return row

    def latest(self, activity_id: int) -> ActivityAnalysis | None:
        return self.session.scalar(
            select(ActivityAnalysis)
            .where(ActivityAnalysis.activity_id == activity_id)
            .order_by(ActivityAnalysis.created_at.desc(), ActivityAnalysis.id.desc())
            .limit(1)
        )
