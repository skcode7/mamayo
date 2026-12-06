from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.orm import Session

from ..activity_notes.kinds import FEEDBACK, INTENTION
from ..activity_notes.repository import ActivityNoteRepository
from ..ai.base import AIMessage, AIProvider, AIProviderError
from ..ai.provider import build_provider
from ..ai.repository import AIModelRepository
from ..ai.use_types import ACTIVITY_ANALYSIS
from ..config import Settings
from ..exercise_feedback.repository import ExerciseFeedbackRepository
from ..models import ActivityAnalysis, AIModelConfig
from ..plans.matching import find_compatible_workout
from ..profile.repository import UserProfileRepository
from ..session_detail.heart_rate import build_heart_rate
from ..sports.repository import ActivityRepository, FitMetricsRepository
from .context import build_analysis_context
from .prompt import build_prompt
from .repository import AnalysisRepository

SYSTEM_PROMPT = (
    "Eres un asistente de entrenamiento de running, fuerza, ciclismo y gym cardio. "
    "Analiza datos deportivos con lenguaje claro y práctico. Distingue entre datos "
    "medidos y datos ausentes: no inventes ejercicios, pesos, distancias ni métricas. "
    "Escribe en español de Ecuador usando tú; no uses voseo (por ejemplo, escribe "
    "'cuida', no 'cuidá'). No des diagnósticos médicos."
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
        self.metrics = FitMetricsRepository(session)
        self.notes = ActivityNoteRepository(session)
        self.models = AIModelRepository(session)
        self.repository = AnalysisRepository(session)
        self.exercise_feedback = ExerciseFeedbackRepository(session)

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

        notes_rows = self.notes.list(activity_id)
        intention = [row.content for row in notes_rows if row.kind == INTENTION]
        feedback = [row.content for row in notes_rows if row.kind == FEEDBACK]
        exercise_feedback = {
            row.exercise_key: row.content
            for row in self.exercise_feedback.list(activity_id)
        }
        metrics = self.metrics.get(activity_id)
        planned = find_compatible_workout(self.session, activity)
        profile = UserProfileRepository(self.session).get()
        heart_rate = build_heart_rate(
            metrics.series if metrics else None,
            profile.max_hr if profile else None,
        )
        context = build_analysis_context(self.session, activity)
        prompt = build_prompt(
            activity,
            intention,
            metrics,
            context,
            feedback=feedback,
            exercise_feedback=exercise_feedback,
            planned_workout=planned,
            heart_rate=heart_rate,
        )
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
