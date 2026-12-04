from __future__ import annotations

from datetime import UTC, datetime

from app.ai.base import AITextResult
from app.activity_notes.kinds import FEEDBACK, INDICATION, INTENTION
from app.analysis.deps import get_analysis_service
from app.analysis.exercises import exercise_key, work_groups
from app.analysis.prompt import build_prompt
from app.analysis.service import AnalysisService
from app.models import (
    AIModelConfig,
    Activity,
    ActivityFitMetrics,
    ActivityNote,
)

SETS = [
    {"set_type": "active", "category": "squat", "exercise": "squat", "duration_seconds": 60.0, "repetitions": 8, "weight_kg": 20.0, "volume_kg": 160.0, "rest_after_seconds": 30.0, "avg_hr": 100, "max_hr": 120, "block": "trabajo"},
    {"set_type": "active", "category": "squat", "exercise": "squat", "duration_seconds": 60.0, "repetitions": 8, "weight_kg": 20.0, "volume_kg": 160.0, "rest_after_seconds": 30.0, "avg_hr": 104, "max_hr": 122, "block": "trabajo"},
    {"set_type": "active", "category": "hip_stability", "exercise": None, "duration_seconds": 40.0, "repetitions": 10, "weight_kg": None, "volume_kg": None, "rest_after_seconds": None, "avg_hr": 95, "max_hr": 110, "block": "trabajo"},
]


class FakeProvider:
    def __init__(self) -> None:
        self.calls: list[dict] = []

    def generate_text(self, *, model, messages, settings=None):
        self.calls.append({"messages": messages})
        return AITextResult(text="Buen trabajo.", input_tokens=1, output_tokens=1)


def seed_activity(session, sport_name: str = "Strength") -> Activity:
    row = Activity(
        external_id=f"a-{sport_name}",
        sport_type=4,
        sport_name=sport_name,
        started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        duration_seconds=1700,
        avg_hr=105,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    session.add(
        ActivityFitMetrics(
            activity_id=row.id,
            status="parsed",
            parser_version=1,
            summary={"sport": "training", "timer_seconds": 1700.0},
            laps=[],
            sets=SETS,
            splits=[],
            structure={"blocks": []},
        )
    )
    session.commit()
    return row


def seed_model(session) -> None:
    session.add(
        AIModelConfig(
            provider="openrouter",
            model="modelo/prueba",
            use_type="activity_analysis",
            display_name="Prueba",
            enabled=True,
            is_default=True,
            settings={"temperature": 0.2, "max_tokens": 800},
        )
    )
    session.commit()


def test_exercise_keys_group_by_category_and_subtype() -> None:
    groups = work_groups(SETS)

    assert [group.key for group in groups] == ["squat:squat", "hip_stability:"]
    assert groups[0].label == "Sentadilla (squat)"
    assert groups[1].label == "Estabilidad de cadera"
    assert len(groups[0].sets) == 2
    assert exercise_key(None, None) == "sin_categoria:"


def test_note_kind_defaults_to_intention_and_accepts_feedback(client, session) -> None:
    activity = seed_activity(session, "Outdoor Run")

    default = client.post(f"/activities/{activity.id}/notes", json={"content": "Planeaba 5k"})
    feedback = client.post(
        f"/activities/{activity.id}/notes",
        json={"content": "Me costó el último bloque", "kind": "feedback"},
    )
    indication = client.post(
        f"/activities/{activity.id}/notes",
        json={"content": "Molestia en rodilla", "kind": "indication"},
    )

    assert default.status_code == 201
    assert default.json()["kind"] == INTENTION
    assert feedback.json()["kind"] == FEEDBACK
    assert indication.status_code == 422


def test_exercise_listing_and_feedback_upsert(client, session) -> None:
    activity = seed_activity(session)

    listing = client.get(f"/activities/{activity.id}/exercises")
    assert listing.status_code == 200
    items = listing.json()["items"]
    assert [item["key"] for item in items] == ["squat:squat", "hip_stability:"]
    assert items[0]["series"] == 2
    assert items[0]["weight_min_kg"] == 20.0
    assert items[0]["rest_avg_seconds"] == 30
    assert items[0]["feedback"] is None

    saved = client.put(
        f"/activities/{activity.id}/exercise-feedback/squat:squat",
        json={"content": "  Puedo subir 2,5 kg  "},
    )
    assert saved.status_code == 200
    assert saved.json()["content"] == "Puedo subir 2,5 kg"

    replaced = client.put(
        f"/activities/{activity.id}/exercise-feedback/squat:squat",
        json={"content": "Subir la próxima"},
    )
    assert replaced.json()["content"] == "Subir la próxima"
    listed = client.get(f"/activities/{activity.id}/exercise-feedback").json()
    assert listed["total"] == 1

    cleared = client.put(
        f"/activities/{activity.id}/exercise-feedback/squat:squat",
        json={"content": "   "},
    )
    assert cleared.status_code == 204
    assert client.get(f"/activities/{activity.id}/exercise-feedback").json()["total"] == 0


def test_exercise_feedback_rejects_unknown_key(client, session) -> None:
    activity = seed_activity(session)

    response = client.put(
        f"/activities/{activity.id}/exercise-feedback/deadlift:barbell_deadlift",
        json={"content": "No existe en la sesión"},
    )

    assert response.status_code == 404


def test_analysis_stores_indication_and_sends_it(app, client, session, settings) -> None:
    activity = seed_activity(session, "Outdoor Run")
    seed_model(session)
    fake = FakeProvider()
    service = AnalysisService(session, settings, provider_factory=lambda c, s: fake)
    app.dependency_overrides[get_analysis_service] = lambda: service
    try:
        response = client.post(
            f"/activities/{activity.id}/analysis",
            json={"indication": "Me sentí bien, molestia leve en el tobillo"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    notes = session.query(ActivityNote).filter_by(activity_id=activity.id).all()
    assert [(note.kind, note.content) for note in notes] == [
        (INDICATION, "Me sentí bien, molestia leve en el tobillo")
    ]
    user_message = fake.calls[0]["messages"][1].content
    assert "Indicación para este análisis:" in user_message
    assert "molestia leve en el tobillo" in user_message


def test_analysis_without_indication_creates_no_note(app, client, session, settings) -> None:
    activity = seed_activity(session, "Outdoor Run")
    seed_model(session)
    fake = FakeProvider()
    service = AnalysisService(session, settings, provider_factory=lambda c, s: fake)
    app.dependency_overrides[get_analysis_service] = lambda: service
    try:
        response = client.post(f"/activities/{activity.id}/analysis", json={"indication": "  "})
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    assert session.query(ActivityNote).filter_by(activity_id=activity.id).count() == 0
    assert "sin indicación adicional" in fake.calls[0]["messages"][1].content


def test_analysis_rejects_long_indication(app, client, session, settings) -> None:
    activity = seed_activity(session, "Outdoor Run")
    seed_model(session)
    fake = FakeProvider()
    service = AnalysisService(session, settings, provider_factory=lambda c, s: fake)
    app.dependency_overrides[get_analysis_service] = lambda: service
    try:
        response = client.post(
            f"/activities/{activity.id}/analysis",
            json={"indication": "x" * 1001},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    assert fake.calls == []


def test_prompt_separates_feedback_sections() -> None:
    activity = Activity(
        external_id="p-1",
        sport_type=4,
        sport_name="Strength",
        started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        duration_seconds=1700,
    )
    metrics = ActivityFitMetrics(
        activity_id=1,
        status="parsed",
        parser_version=1,
        summary={"sport": "training", "timer_seconds": 1700.0},
        laps=[],
        sets=SETS,
        splits=[],
        structure={"blocks": []},
    )
    prompt = build_prompt(
        activity,
        ["Fuerza de piernas"],
        metrics,
        feedback=["Último bloque muy pesado"],
        indication="Molestia leve en el tobillo",
        exercise_feedback={"squat:squat": "Puedo subir 2,5 kg"},
    )

    assert "- Intención declarada:" in prompt
    assert "- Indicación para este análisis:" in prompt
    assert "  - Molestia leve en el tobillo" in prompt
    assert "- Retroalimentación del usuario:" in prompt
    assert "## Retroalimentación por ejercicio" in prompt
    assert "- Sentadilla (squat): Puedo subir 2,5 kg" in prompt
    assert prompt.count("## Retroalimentación por ejercicio") == 1


def test_prompt_without_inputs_says_so() -> None:
    activity = Activity(
        external_id="p-2",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        duration_seconds=600,
    )
    prompt = build_prompt(activity, [], None, None)

    assert "sin indicación adicional" in prompt
    assert "sin retroalimentación de la sesión" in prompt
    assert "## Retroalimentación por ejercicio" not in prompt
