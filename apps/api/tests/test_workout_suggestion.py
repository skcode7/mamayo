from __future__ import annotations

from datetime import date

import pytest

from app.ai.base import AITextResult
from app.models import AIModelConfig, ScheduledWorkout, WorkoutSuggestion
from app.plans.repository import ScheduleRepository
from app.session_detail.segments import build_session_segments
from app.sports.repository import ActivityRepository
from app.workout_suggestion.deps import get_workout_suggestion_service
from app.workout_suggestion.service import (
    SuggestionConflictError,
    SuggestionProviderError,
    SuggestionUnavailableError,
    WorkoutSuggestionService,
)
from app.models import Activity

TARGET = date(2026, 12, 14)

VALID = """```json
{
  "sport": "running",
  "title": "Rodaje suave",
  "duration_seconds": 2700,
  "intensity": "Z2",
  "summary": "Rodaje cómodo de 45 minutos.",
  "rationale": "La carga de 7 días es baja y hay una sesión de fuerza al día siguiente.",
  "phases": [
    {"kind": "warmup", "duration_seconds": 600, "intensity": "Z1", "target": "10:00"},
    {"kind": "work", "duration_seconds": 1800, "intensity": "Z2", "target": "30:00"},
    {"kind": "cooldown", "duration_seconds": 300, "intensity": "Z1", "target": "5:00"}
  ]
}
```"""

STRENGTH_WITH_DISTANCE = """{
  "sport": "strength",
  "title": "Fuerza",
  "duration_seconds": 2400,
  "summary": "Bloques de fuerza.",
  "rationale": "Toca fuerza.",
  "phases": [{"kind": "block", "distance_meters": 5000, "target": "5 km"}]
}"""


class FakeProvider:
    def __init__(self, text: str = VALID, error: Exception | None = None) -> None:
        self.text = text
        self.error = error
        self.calls: list[dict] = []

    def generate_text(self, *, model, messages, settings=None):
        self.calls.append({"model": model, "messages": messages})
        if self.error:
            raise self.error
        return AITextResult(text=self.text, input_tokens=10, output_tokens=20)


def seed_model(session, *, enabled: bool = True) -> AIModelConfig:
    row = AIModelConfig(
        provider="openrouter",
        model="google/gemini-3.7-flash",
        use_type="workout_generation",
        display_name="Generador",
        enabled=enabled,
        is_default=True,
        settings={"temperature": 0.2},
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def service(session, settings, fake: FakeProvider | None = None):
    fake = fake or FakeProvider()
    return WorkoutSuggestionService(
        session, settings, provider_factory=lambda config, current: fake
    )


def test_generate_persists_pending_with_phases(session, settings) -> None:
    seed_model(session)
    fake = FakeProvider()

    row = service(session, settings, fake).generate(TARGET)

    assert row.status == "pending"
    assert row.sport == "running"
    assert row.target_date == TARGET
    assert len(row.phases) == 3
    assert row.phases[0]["kind"] == "warmup"
    assert "no inventes" in fake.calls[0]["messages"][0].content.lower()
    assert "propón una sesión" in fake.calls[0]["messages"][1].content.lower()
    assert session.query(WorkoutSuggestion).count() == 1
    assert session.query(ScheduledWorkout).count() == 0


def test_generate_supersedes_previous_pending(session, settings) -> None:
    seed_model(session)
    first = service(session, settings).generate(TARGET)
    second = service(session, settings).generate(TARGET)

    assert second.status == "pending"
    stored = session.get(WorkoutSuggestion, first.id)
    assert stored is not None
    assert stored.status == "superseded"


def test_generate_conflicts_with_planned_workout(session, settings) -> None:
    seed_model(session)
    session.add(
        ScheduledWorkout(
            external_key="plan:1:1",
            date=TARGET,
            name="P10576",
            status="Not started",
        )
    )
    session.commit()

    with pytest.raises(SuggestionConflictError):
        service(session, settings).generate(TARGET)


def test_generate_requires_model(session, settings) -> None:
    with pytest.raises(SuggestionUnavailableError):
        service(session, settings).generate(TARGET)


def test_invalid_response_is_saved_failed(session, settings) -> None:
    seed_model(session)

    with pytest.raises(SuggestionProviderError):
        service(session, settings, FakeProvider("no es json")).generate(TARGET)

    row = session.query(WorkoutSuggestion).one()
    assert row.status == "failed"
    assert row.error


def test_strength_cannot_use_distance(session, settings) -> None:
    seed_model(session)

    with pytest.raises(SuggestionProviderError):
        service(session, settings, FakeProvider(STRENGTH_WITH_DISTANCE)).generate(TARGET)

    assert session.query(WorkoutSuggestion).one().status == "failed"


def test_approve_creates_local_session_and_is_idempotent(session, settings) -> None:
    seed_model(session)
    subject = service(session, settings).generate(TARGET)

    approved = service(session, settings).approve(subject.id)

    assert approved.status == "approved"
    assert approved.scheduled_workout_id is not None
    workout = session.get(ScheduledWorkout, approved.scheduled_workout_id)
    assert workout is not None
    assert workout.origin == "app"
    assert workout.external_key == f"suggestion:{subject.id}"
    assert workout.date == TARGET
    assert workout.sport_type == 100
    assert workout.estimated_seconds == 2700
    assert workout.structure["source"] == "suggestion"
    assert session.query(ScheduledWorkout).count() == 1

    with pytest.raises(SuggestionConflictError):
        service(session, settings).approve(subject.id)
    assert session.query(ScheduledWorkout).count() == 1


def test_approve_reuses_existing_local_session(session, settings) -> None:
    seed_model(session)
    subject = service(session, settings).generate(TARGET)
    session.add(
        ScheduledWorkout(
            external_key=f"suggestion:{subject.id}",
            date=TARGET,
            name="Rodaje suave",
            origin="app",
        )
    )
    session.commit()

    approved = service(session, settings).approve(subject.id)

    assert session.query(ScheduledWorkout).count() == 1
    assert approved.scheduled_workout_id is not None


def test_dismiss_does_not_create_session(session, settings) -> None:
    seed_model(session)
    subject = service(session, settings).generate(TARGET)

    dismissed = service(session, settings).dismiss(subject.id)

    assert dismissed.status == "dismissed"
    assert session.query(ScheduledWorkout).count() == 0
    with pytest.raises(SuggestionConflictError):
        service(session, settings).dismiss(subject.id)


def test_latest_returns_most_recent(session, settings) -> None:
    seed_model(session)
    first = service(session, settings).generate(TARGET)
    second = service(session, settings).generate(TARGET)

    latest = service(session, settings).latest(TARGET)

    assert latest is not None
    assert latest.id == second.id
    assert latest.id != first.id
    assert service(session, settings).latest(date(2026, 12, 20)) is None


def test_router_generate_approve_and_query(session, settings, client, app) -> None:
    seed_model(session)
    fake = FakeProvider()
    app.dependency_overrides[get_workout_suggestion_service] = lambda: service(
        session, settings, fake
    )
    try:
        created = client.post(
            "/workouts/suggestions",
            json={"target_date": TARGET.isoformat()},
        )
        assert created.status_code == 201
        body = created.json()
        assert body["status"] == "pending"
        assert len(body["phases"]) == 3

        latest = client.get(f"/workouts/suggestions?date={TARGET.isoformat()}")
        assert latest.status_code == 200
        assert latest.json()["suggestion"]["id"] == body["id"]

        approved = client.post(f"/workouts/suggestions/{body['id']}/approve")
        assert approved.status_code == 200
        assert approved.json()["status"] == "approved"
        assert approved.json()["scheduled_workout_id"] is not None

        again = client.post(f"/workouts/suggestions/{body['id']}/approve")
        assert again.status_code == 409
        assert client.post("/workouts/suggestions/999/approve").status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_router_reports_missing_configuration(session, settings, client, app) -> None:
    app.dependency_overrides[get_workout_suggestion_service] = lambda: service(
        session, settings
    )
    try:
        response = client.post("/workouts/suggestions", json={"target_date": TARGET.isoformat()})
        assert response.status_code == 503
    finally:
        app.dependency_overrides.clear()


def test_router_reports_invalid_model_output(session, settings, client, app) -> None:
    seed_model(session)
    app.dependency_overrides[get_workout_suggestion_service] = lambda: service(
        session, settings, FakeProvider("no json")
    )
    try:
        response = client.post("/workouts/suggestions", json={"target_date": TARGET.isoformat()})
        assert response.status_code == 502
    finally:
        app.dependency_overrides.clear()


def test_router_conflicts_when_workout_exists(session, settings, client, app) -> None:
    seed_model(session)
    session.add(
        ScheduledWorkout(
            external_key="plan:1:1", date=TARGET, name="P10576", status="Planned"
        )
    )
    session.commit()
    app.dependency_overrides[get_workout_suggestion_service] = lambda: service(
        session, settings
    )
    try:
        response = client.post("/workouts/suggestions", json={"target_date": TARGET.isoformat()})
        assert response.status_code == 409
    finally:
        app.dependency_overrides.clear()


def test_suggestion_is_ignored_by_activity_matching(session) -> None:
    session.add(
        ScheduledWorkout(
            external_key="suggestion:1",
            date=TARGET,
            name="Rodaje suave",
            sport_type=100,
            origin="app",
            structure={"source": "suggestion", "phases": []},
        )
    )
    activity = Activity(
        external_id="run-local",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=None,
    )
    session.add(activity)
    session.commit()
    session.refresh(activity)

    from app.plans.matching import find_compatible_workout

    assert find_compatible_workout(session, activity) is None


def test_coros_upsert_keeps_app_session(session) -> None:
    from app.plans.base import ScheduleRecord

    session.add(
        ScheduledWorkout(
            external_key="suggestion:1",
            date=TARGET,
            name="Rodaje suave",
            origin="app",
        )
    )
    session.commit()
    repo = ScheduleRepository(session)
    repo.upsert(
        ScheduleRecord(
            date=TARGET,
            name="P10576",
            plan_external_id="1",
            id_in_plan=1,
            estimated_seconds=2700,
        ),
        raw_payload_id=None,
    )

    app_rows = session.query(ScheduledWorkout).filter_by(origin="app").all()
    assert len(app_rows) == 1
    assert session.query(ScheduledWorkout).count() == 2
