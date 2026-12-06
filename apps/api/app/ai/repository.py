from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import AIModelConfig
from ..time import utcnow


class AIModelRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def list(self, use_type: str | None = None) -> list[AIModelConfig]:
        statement = select(AIModelConfig).order_by(
            AIModelConfig.use_type, AIModelConfig.provider, AIModelConfig.model
        )
        if use_type:
            statement = statement.where(AIModelConfig.use_type == use_type)
        return list(self.session.scalars(statement).all())

    def get(self, model_id: int) -> AIModelConfig | None:
        return self.session.get(AIModelConfig, model_id)

    def create(self, values: dict) -> AIModelConfig:
        row = AIModelConfig(**values)
        self.session.add(row)
        if row.is_default:
            self.session.flush()
            for other in self.session.scalars(
                select(AIModelConfig).where(
                    AIModelConfig.use_type == row.use_type,
                    AIModelConfig.id != row.id,
                )
            ).all():
                other.is_default = False
        self.session.commit()
        self.session.refresh(row)
        return row

    def default(self, use_type: str) -> AIModelConfig | None:
        return self.session.scalar(
            select(AIModelConfig)
            .where(
                AIModelConfig.use_type == use_type,
                AIModelConfig.enabled.is_(True),
                AIModelConfig.is_default.is_(True),
            )
            .limit(1)
        )

    def update(self, model_id: int, values: dict) -> AIModelConfig | None:
        row = self.get(model_id)
        if row is None:
            return None
        allowed = {
            "display_name",
            "base_url",
            "enabled",
            "is_default",
            "settings",
            "prompt_append",
        }
        for key, value in values.items():
            if key in allowed:
                setattr(row, key, value)
        if values.get("is_default") is True:
            for other in self.session.scalars(
                select(AIModelConfig).where(
                    AIModelConfig.use_type == row.use_type,
                    AIModelConfig.id != row.id,
                )
            ).all():
                other.is_default = False
        row.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return row

    def delete(self, model_id: int) -> bool:
        row = self.get(model_id)
        if row is None:
            return False
        self.session.delete(row)
        self.session.commit()
        return True
