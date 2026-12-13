from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import date, timedelta

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..ai.base import AIMessage, AIProvider, AIProviderError
from ..ai.provider import build_provider
from ..ai.repository import AIModelRepository
from ..ai.use_types import WORKOUT_GENERATION
from ..config import Settings
from ..goals.service import local_today
from ..models import AIModelConfig, ScheduledWorkout, WorkoutSuggestion
from ..time import utcnow
from ..workout_context.context import build_workout_context
from .prompt import SYSTEM_PROMPT, build_suggestion_prompt
from .repository import WorkoutSuggestionRepository
from .schemas import SuggestionContent, WorkoutSuggestionRead

SPORT_TO_ACTIVITY = {
    "running": 100,
    "trail": 101,
    "cycling": 200,
    "strength": 4,
    "gym_cardio": 400,
}
JSON_BLOCK = re.compile(r"\{.*\}", re.DOTALL)


class SuggestionNotFoundError(RuntimeError):
    pass


class SuggestionConflictError(RuntimeError):
    pass


class SuggestionUnavailableError(RuntimeError):
    pass


class SuggestionProviderError(RuntimeError):
    pass


def parse_suggestion_json(text: str) -> SuggestionContent:
    match = JSON_BLOCK.search(text or "")
    if match is None:
        raise ValueError("La respuesta no contiene un objeto JSON.")
    try:
        payload = json.loads(match.group(0))
    except ValueError as exc:
        raise ValueError("La respuesta no es JSON válido.") from exc
    return SuggestionContent.model_validate(payload)


class WorkoutSuggestionService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        provider_factory: Callable[
            [AIModelConfig, Settings], AIProvider
        ] = build_provider,
    ) -> None:
        self.session = session
        self.settings = settings
        self.provider_factory = provider_factory
        self.repository = WorkoutSuggestionRepository(session)
        self.models = AIModelRepository(session)

    def default_target_date(self) -> date:
        return local_today(self.session) + timedelta(days=1)

    def latest(
        self, target_date: date | None = None
    ) -> WorkoutSuggestionRead | None:
        row = self.repository.latest(target_date or self.default_target_date())
        return WorkoutSuggestionRead.from_row(row) if row else None

    def generate(self, target_date: date | None = None) -> WorkoutSuggestionRead:
        target = target_date or self.default_target_date()
        existing = self.session.scalar(
            select(ScheduledWorkout).where(
                ScheduledWorkout.date == target,
                or_(
                    ScheduledWorkout.status.is_(None),
                    ScheduledWorkout.status != "Completed",
                ),
            ).limit(1)
        )
        if existing is not None:
            raise SuggestionConflictError(
                "Ya hay una sesión planificada para esa fecha."
            )

        model = self.models.default(WORKOUT_GENERATION)
        if model is None:
            raise SuggestionUnavailableError(
                "Configura un modelo de Generación de workouts en Ajustes de IA."
            )
        try:
            provider = self.provider_factory(model, self.settings)
        except AIProviderError as exc:
            raise SuggestionUnavailableError(str(exc)) from exc

        context = build_workout_context(self.session)
        context["target"] = {"date": target.isoformat(), "has_planned_workout": False}
        prompt = build_suggestion_prompt(
            context,
            target,
            profile_notes=None,
        )

        for row in self.repository.pending_rows(target):
            row.status = "superseded"

        try:
            result = provider.generate_text(
                model=model.model,
                messages=[
                    AIMessage(role="system", content=SYSTEM_PROMPT),
                    AIMessage(role="user", content=prompt),
                ],
                settings=model.settings,
            )
            content = parse_suggestion_json(result.text)
        except (AIProviderError, ValueError) as exc:
            self.session.add(
                WorkoutSuggestion(
                    target_date=target,
                    status="failed",
                    sport="running",
                    title="Sugerencia no generada",
                    summary="",
                    rationale="",
                    provider=model.provider,
                    model=model.model,
                    prompt=prompt,
                    error=str(exc),
                )
            )
            self.session.commit()
            raise SuggestionProviderError(
                "El modelo no devolvió una sugerencia válida. Intenta de nuevo."
            ) from exc

        row = WorkoutSuggestion(
            target_date=target,
            status="pending",
            sport=content.sport,
            title=content.title,
            summary=content.summary,
            rationale=content.rationale,
            duration_seconds=content.duration_seconds,
            intensity=content.intensity,
            phases=[phase.model_dump() for phase in content.phases],
            model_config_id=model.id,
            provider=model.provider,
            model=model.model,
            prompt=prompt,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        )
        self.session.add(row)
        self.session.commit()
        self.session.refresh(row)
        return WorkoutSuggestionRead.from_row(row)

    def approve(self, suggestion_id: int) -> WorkoutSuggestionRead:
        row = self._pending(suggestion_id)
        workout = self._scheduled_workout(row)
        row.status = "approved"
        row.scheduled_workout_id = workout.id
        row.decided_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return WorkoutSuggestionRead.from_row(row)

    def dismiss(self, suggestion_id: int) -> WorkoutSuggestionRead:
        row = self._pending(suggestion_id)
        row.status = "dismissed"
        row.decided_at = utcnow()
        self.session.commit()
        self.session.refresh(row)
        return WorkoutSuggestionRead.from_row(row)

    def _pending(self, suggestion_id: int) -> WorkoutSuggestion:
        row = self.repository.get(suggestion_id)
        if row is None:
            raise SuggestionNotFoundError("Sugerencia no encontrada.")
        if row.status != "pending":
            raise SuggestionConflictError(
                "La sugerencia ya no está pendiente."
            )
        return row

    def _scheduled_workout(self, row: WorkoutSuggestion) -> ScheduledWorkout:
        if row.scheduled_workout_id is not None:
            existing = self.session.get(
                ScheduledWorkout, row.scheduled_workout_id
            )
            if existing is not None:
                return existing
        key = f"suggestion:{row.id}"
        workout = self.session.scalar(
            select(ScheduledWorkout).where(
                ScheduledWorkout.external_key == key
            )
        )
        if workout is None:
            workout = ScheduledWorkout(
                external_key=key,
                date=row.target_date,
                name=row.title[:128],
                sport_type=SPORT_TO_ACTIVITY.get(row.sport),
                status="Planned",
                estimated_seconds=row.duration_seconds,
                structure={
                    "source": "suggestion",
                    "phases": list(row.phases or []),
                },
                origin="app",
            )
            self.session.add(workout)
            self.session.flush()
        return workout
