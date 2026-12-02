from __future__ import annotations

from datetime import UTC, datetime

import pytest

from app.ai.base import AITextResult, AIProviderError
from app.analysis.deps import get_analysis_service
from app.analysis.service import (
    ActivityNotFoundError,
    AnalysisProviderError,
    AnalysisService,
    AnalysisUnavailableError,
)
from app.models import AIModelConfig, Activity, ActivityNote


class FakeProvider:
    def __init__(self, result: AITextResult | None = None, error: Exception | None = None):
        self.result = result or AITextResult(
            text="Buen esfuerzo, cuida la recuperación.",
            input_tokens=10,
            output_tokens=20,
        )
        self.error = error
        self.calls: list[dict] = []

    def generate_text(self, *, model, messages, settings=None):
        self.calls.append(
            {"model": model, "messages": messages, "settings": settings}
        )
        if self.error:
            raise self.error
        return self.result


def seed_model(session) -> AIModelConfig:
    row = AIModelConfig(
        provider="openrouter",
        model="deepseek/deepseek-v4.1-flash",
        use_type="activity_analysis",
        display_name="Modelo de prueba",
        enabled=True,
        is_default=True,
        settings={"temperature": 0.2, "max_tokens": 800},
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def seed_activity(session) -> Activity:
    row = Activity(
        external_id="a-1",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 29, 12, 0, tzinfo=UTC),
        duration_seconds=3600,
        distance_meters=10000,
        avg_pace_seconds_per_km=360,
        avg_hr=150,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_generate_analysis_with_notes(session, settings) -> None:
    activity = seed_activity(session)
    model = seed_model(session)
    model.prompt_append = "Usa un tono directo y menciona la recuperación."
    session.commit()
    session.add(ActivityNote(activity_id=activity.id, content="Me sentí fuerte."))
    session.commit()
    fake = FakeProvider()

    service = AnalysisService(
        session, settings, provider_factory=lambda config, current: fake
    )
    row = service.generate(activity.id)

    assert row.status == "completed"
    assert row.content == "Buen esfuerzo, cuida la recuperación."
    assert row.input_tokens == 10
    assert "Me sentí fuerte." in row.prompt
    assert fake.calls[0]["model"] == "deepseek/deepseek-v4.1-flash"
    assert "Usa un tono directo" in fake.calls[0]["messages"][0].content
    assert service.latest(activity.id).id == row.id


def test_generate_without_model_is_unavailable(session, settings) -> None:
    activity = seed_activity(session)

    with pytest.raises(AnalysisUnavailableError):
        AnalysisService(session, settings).generate(activity.id)


def test_provider_error_is_stored(session, settings) -> None:
    activity = seed_activity(session)
    seed_model(session)
    fake = FakeProvider(error=AIProviderError("OpenRouter respondió 500."))

    service = AnalysisService(
        session, settings, provider_factory=lambda config, current: fake
    )
    with pytest.raises(AnalysisProviderError):
        service.generate(activity.id)

    latest = service.latest(activity.id)
    assert latest is not None
    assert latest.status == "failed"
    assert "500" in latest.error


def test_deleted_activity_is_not_found(session, settings) -> None:
    activity = seed_activity(session)
    activity.deleted_at = datetime.now(UTC)
    session.commit()

    with pytest.raises(ActivityNotFoundError):
        AnalysisService(session, settings).generate(activity.id)


def test_router_generates_and_reads_analysis(app, client, session, settings) -> None:
    activity = seed_activity(session)
    seed_model(session)
    fake = FakeProvider()
    service = AnalysisService(
        session, settings, provider_factory=lambda config, current: fake
    )
    app.dependency_overrides[get_analysis_service] = lambda: service
    try:
        generated = client.post(f"/activities/{activity.id}/analysis")
        assert generated.status_code == 201
        assert generated.json()["status"] == "completed"
        assert generated.json()["model"] == "deepseek/deepseek-v4.1-flash"

        latest = client.get(f"/activities/{activity.id}/analysis")
        assert latest.status_code == 200
        assert latest.json()["content"] == generated.json()["content"]
    finally:
        app.dependency_overrides.clear()


def test_router_returns_503_without_model(app, client, session, settings) -> None:
    activity = seed_activity(session)

    response = client.post(f"/activities/{activity.id}/analysis")
    assert response.status_code == 503
    assert client.get(f"/activities/{activity.id}/analysis").status_code == 404
