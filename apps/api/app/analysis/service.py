from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.orm import Session

from ..activity_notes.repository import ActivityNoteRepository
from ..ai.base import AIMessage, AIProvider, AIProviderError
from ..ai.provider import build_provider
from ..ai.repository import AIModelRepository
from ..ai.use_types import ACTIVITY_ANALYSIS
from ..config import Settings
from ..models import Activity, ActivityAnalysis, AIModelConfig
from ..sports.repository import ActivityRepository
from .repository import AnalysisRepository

SYSTEM_PROMPT = (
    "Eres un asistente de entrenamiento. Analiza datos deportivos con lenguaje "
    "claro y práctico. Escribe en español de Ecuador usando tú; no uses voseo "
    "(por ejemplo, escribe 'cuida', no 'cuidá'). No des diagnósticos médicos ni "
    "inventes información."
)


def build_system_prompt(prompt_append: str | None) -> str:
    if prompt_append and prompt_append.strip():
        return f"{SYSTEM_PROMPT}\n\n{prompt_append.strip()}"
    return SYSTEM_PROMPT


class ActivityNotFoundError(RuntimeError):
    pass


class AnalysisUnavailableError(RuntimeError):
    pass


class AnalysisProviderError(RuntimeError):
    pass


def build_prompt(activity: Activity, notes: list[str]) -> str:
    values = [
        f"Deporte: {activity.sport_name}",
        f"Fecha: {activity.started_at.isoformat() if activity.started_at else '—'}",
        f"Distancia: {activity.distance_meters or 0} metros",
        f"Duración: {activity.duration_seconds or 0} segundos",
        f"Ritmo: {activity.avg_pace_seconds_per_km or '—'} s/km",
        f"FC media: {activity.avg_hr or '—'} ppm",
        f"Calorías: {activity.calories or '—'}",
        f"Series: {activity.sets or '—'}",
    ]
    note_text = "\n".join(f"- {note}" for note in notes) if notes else "Sin notas."
    return (
        "Analiza esta actividad de entrenamiento.\n\n"
        + "\n".join(values)
        + "\n\nNotas del usuario:\n"
        + note_text
        + "\n\nResponde en español de Ecuador con tú y sin voseo, en 4 a 6 frases: "
        "esfuerzo, ejecución, qué cuidar y una recomendación concreta. No des "
        "diagnóstico médico ni inventes datos."
    )


class AnalysisService:
    def __init__(
        self,
        session: Session,
        settings: Settings,
        provider_factory: Callable[[AIModelConfig, Settings], AIProvider] = build_provider,
    ) -> None:
        self.session = session
        self.settings = settings
        self.provider_factory = provider_factory
        self.activities = ActivityRepository(session)
        self.notes = ActivityNoteRepository(session)
        self.models = AIModelRepository(session)
        self.repository = AnalysisRepository(session)

    def latest(self, activity_id: int) -> ActivityAnalysis | None:
        if self.activities.get(activity_id) is None:
            raise ActivityNotFoundError("Actividad no encontrada.")
        return self.repository.latest(activity_id)

    def generate(self, activity_id: int) -> ActivityAnalysis:
        activity = self.activities.get(activity_id)
        if activity is None:
            raise ActivityNotFoundError("Actividad no encontrada.")

        model = self.models.default(ACTIVITY_ANALYSIS)
        if model is None:
            raise AnalysisUnavailableError(
                "No hay un modelo de texto habilitado."
            )

        notes = [note.content for note in self.notes.list(activity_id)]
        prompt = build_prompt(activity, notes)
        try:
            provider = self.provider_factory(model, self.settings)
        except AIProviderError as exc:
            raise AnalysisUnavailableError(str(exc)) from exc

        try:
            result = provider.generate_text(
                model=model.model,
                messages=[
                    AIMessage(
                        role="system",
                        content=build_system_prompt(model.prompt_append),
                    ),
                    AIMessage(role="user", content=prompt),
                ],
                settings=model.settings,
            )
        except AIProviderError as exc:
            self.repository.create(
                activity_id=activity_id,
                model_config_id=model.id,
                provider=model.provider,
                model=model.model,
                status="failed",
                prompt=prompt,
                content=None,
                error=str(exc),
                input_tokens=None,
                output_tokens=None,
            )
            raise AnalysisProviderError(str(exc)) from exc

        return self.repository.create(
            activity_id=activity_id,
            model_config_id=model.id,
            provider=model.provider,
            model=model.model,
            status="completed",
            prompt=prompt,
            content=result.text,
            error=None,
            input_tokens=result.input_tokens,
            output_tokens=result.output_tokens,
        )
