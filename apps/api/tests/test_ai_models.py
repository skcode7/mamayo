from __future__ import annotations

from app.ai.repository import AIModelRepository
from app.models import AIModelConfig


def seed_model(session, *, model: str = "deepseek/deepseek-v4.1-flash", default: bool = True):
    row = AIModelConfig(
        provider="openrouter",
        model=model,
        use_type="activity_analysis",
        display_name=model,
        base_url="https://openrouter.ai/api/v1",
        enabled=True,
        is_default=default,
        settings={"temperature": 0.2, "max_tokens": 800},
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_default_model_and_history(session) -> None:
    repo = AIModelRepository(session)
    first = seed_model(session)
    second = seed_model(session, model="google/gemini-3.7-flash", default=False)

    assert repo.default("activity_analysis").id == first.id
    assert len(repo.list("activity_analysis")) == 2

    repo.update(second.id, {"is_default": True})
    assert repo.default("activity_analysis").id == second.id
    assert repo.get(first.id).is_default is False


def test_router_lists_and_updates_models(session, client) -> None:
    model = seed_model(session)

    created = client.post(
        "/ai/models",
        json={
            "provider": "openrouter",
            "model": "google/gemini-3.7-flash",
            "use_type": "activity_analysis",
            "display_name": "Gemini 3.7 Flash",
            "base_url": "https://openrouter.ai/api/v1",
            "enabled": True,
            "is_default": False,
            "settings": {"temperature": 0.3},
            "prompt_append": "Prioriza señales de recuperación."
        },
    )
    assert created.status_code == 201
    assert created.json()["model"] == "google/gemini-3.7-flash"
    assert created.json()["prompt_append"] == "Prioriza señales de recuperación."

    listing = client.get("/ai/models?use_type=activity_analysis")
    assert listing.status_code == 200
    assert listing.json()["total"] == 2
    assert listing.json()["items"][0]["model"] == model.model
    assert "api_key" not in listing.text

    patched = client.patch(f"/ai/models/{model.id}", json={"enabled": False})
    assert patched.status_code == 200
    assert patched.json()["enabled"] is False

    assert client.patch("/ai/models/999", json={"enabled": False}).status_code == 404


def test_router_deletes_default_model(session, client) -> None:
    model = seed_model(session)

    deleted = client.delete(f"/ai/models/{model.id}")
    assert deleted.status_code == 204
    assert deleted.content == b""
    assert AIModelRepository(session).default("activity_analysis") is None
    assert client.get("/ai/models?use_type=activity_analysis").json()["total"] == 0

    missing = client.delete(f"/ai/models/{model.id}")
    assert missing.status_code == 404


def test_workout_generation_use_type_with_low_reasoning(session, client) -> None:
    created = client.post(
        "/ai/models",
        json={
            "provider": "openrouter",
            "model": "google/gemini-3.7-flash",
            "use_type": "workout_generation",
            "display_name": "Generador de workouts",
            "base_url": "https://openrouter.ai/api/v1",
            "is_default": True,
            "settings": {"reasoning": {"effort": "low"}},
        },
    )
    assert created.status_code == 201
    assert created.json()["use_type"] == "workout_generation"
    assert created.json()["settings"] == {"reasoning": {"effort": "low"}}

    assert AIModelRepository(session).default("activity_analysis") is None
    assert AIModelRepository(session).default("workout_generation").id == created.json()["id"]
    assert "api_key" not in client.get("/ai/models").text
