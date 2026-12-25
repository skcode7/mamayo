from __future__ import annotations

import asyncio
from datetime import UTC, date, datetime

from app.models import HealthDaily
from app.profile.coros import parse_fitness_assessment, parse_user_info
from app.profile.schemas import (
    ApplyImportRequest,
    FitnessInput,
    OnboardingRequest,
    ProfileUpdate,
    WeightCreate,
)
from app.profile.service import ProfileService, compute_hr_zones
from app.time import local_date

USER_INFO = """User Profile Information
========================

Height: 168.0 cm
Weight: 75.2 kg
Birthday: 1984-03-09 (Age: 42)
Gender: Male
Nickname: karlos"""

FITNESS = """EvoLab Overview
========================

VO2max: 42
Running Level: 73
Threshold Pace: 5:12 /km
5 km Prediction: 24:57
10 km Prediction: 52:11
Half Marathon Prediction: 1:57:55
Marathon Prediction: 4:10:47"""


class FakeSource:
    async def fetch_user_info(self) -> str:
        return USER_INFO

    async def fetch_fitness_assessment(self) -> str:
        return FITNESS


def test_parse_coros_profile() -> None:
    user = parse_user_info(USER_INFO)
    fitness = parse_fitness_assessment(FITNESS)

    assert user == {
        "nickname": "karlos",
        "height_cm": 168.0,
        "weight_kg": 75.2,
        "birth_date": date(1984, 3, 9),
        "gender": "male",
    }
    assert fitness["vo2max"] == 42
    assert fitness["running_level"] == 73
    assert fitness["threshold_pace_seconds_per_km"] == 312
    assert fitness["predictions"]["five_k"] == 1497


def test_parse_fitness_assessment_missing_fields() -> None:
    fitness = parse_fitness_assessment("EvoLab Overview\n\nVO2max: 42")

    assert fitness == {
        "vo2max": 42.0,
        "running_level": None,
        "threshold_pace_seconds_per_km": None,
        "predictions": None,
    }


def test_local_date_uses_profile_timezone() -> None:
    fixed = datetime(2026, 12, 3, 0, 26, tzinfo=UTC)

    assert local_date("America/Guayaquil", fixed) == date(2026, 12, 2)
    assert local_date("Zona/Invalida", fixed) == date(2026, 12, 2)


def test_profile_dates_use_local_timezone(session, settings, monkeypatch) -> None:
    fixed = datetime(2026, 12, 3, 0, 26, tzinfo=UTC)
    monkeypatch.setattr("app.profile.service.utcnow", lambda: fixed)
    service = ProfileService(session, settings, FakeSource())

    asyncio.run(
        service.onboarding(
            OnboardingRequest(
                nickname="karlos",
                height_cm=168,
                birth_date=date(1984, 3, 9),
                gender="male",
                timezone="America/Guayaquil",
                units="metric",
                weight_kg=75.2,
                fitness=FitnessInput(vo2max=42),
            )
        )
    )
    assert service.weights.latest().measured_on == date(2026, 12, 2)
    assert service.fitness.list()[0].captured_on == date(2026, 12, 2)

    service.apply_import(
        ApplyImportRequest(
            weight_kg=74.0,
            fitness=FitnessInput(vo2max=43),
        )
    )
    assert service.weights.latest().measured_on == date(2026, 12, 2)
    assert service.fitness.list()[0].captured_on == date(2026, 12, 2)


def test_compute_hr_zones() -> None:
    zones = compute_hr_zones(200)

    assert len(zones) == 5
    assert zones[0]["min_bpm"] == 100
    assert zones[0]["max_bpm"] == 120
    assert zones[-1]["min_bpm"] == 180
    assert zones[-1]["max_bpm"] == 200


def test_profile_onboarding_import_and_update(session, settings) -> None:
    today = local_date("America/Guayaquil")
    current = settings.model_copy(update={"auth_email": "owner@example.com"})
    service = ProfileService(session, current, FakeSource())

    imported = asyncio.run(service.import_coros())
    assert imported.email == "owner@example.com"
    assert imported.nickname == "karlos"
    assert imported.fitness is not None
    assert imported.fitness.vo2max == 42

    profile = asyncio.run(
        service.onboarding(
            OnboardingRequest(
                nickname="karlos",
                height_cm=168,
                birth_date=date(1984, 3, 9),
                gender="male",
                timezone="America/Guayaquil",
                units="metric",
                weight_kg=75.2,
                max_hr=190,
                weekly_goal_target_meters=15000,
                fitness=FitnessInput(
                    vo2max=42,
                    running_level=73,
                    threshold_pace_seconds_per_km=312,
                    predictions={"five_k": 1497},
                ),
            )
        )
    )
    assert profile.onboarding_required is False
    assert profile.current_weight_kg == 75.2
    assert profile.hr_zones is not None
    assert len(profile.hr_zones) == 5

    updated = service.update(ProfileUpdate(max_hr=200))
    assert updated.hr_zones is not None
    assert updated.hr_zones[0]["min_bpm"] == 100

    weight = service.add_weight(
        WeightCreate(
            measured_on=today,
            weight_kg=74.5,
            body_fat_pct=18.4,
            muscle_mass_kg=58.1,
            body_water_pct=55.2,
            bone_mass_kg=3.1,
            visceral_fat=7,
            bmr_kcal=1680,
            metabolic_age=38,
            protein_pct=17.9,
        )
    )
    assert weight.weight_kg == 74.5
    assert weight.body_fat_pct == 18.4
    assert weight.muscle_mass_kg == 58.1
    assert weight.visceral_fat == 7
    assert service.get().current_weight_kg == 74.5

    applied = service.apply_import(
        ApplyImportRequest(
            height_cm=169,
            weight_kg=74.0,
            fitness=FitnessInput(vo2max=43),
        )
    )
    assert applied.height_cm == 169
    assert applied.current_weight_kg == 74.0

    session.add(
        HealthDaily(
            date=today,
            sleep_total_minutes=420,
            hrv_avg_ms=55,
            resting_hr=50,
        )
    )
    session.commit()
    history = service.history(30)
    assert len(history.weights) == 3
    assert history.fitness
    assert history.health[0].sleep_total_minutes == 420

    page = service.health_page(offset=0, limit=10)
    assert page.total == 1
    assert page.has_more is False
    assert page.items[0].resting_hr == 50


def test_profile_api(client) -> None:
    today = local_date("America/Guayaquil")
    initial = client.get("/profile")
    assert initial.status_code == 200
    assert initial.json()["onboarding_required"] is True

    onboarding = client.post(
        "/profile/onboarding",
        json={
            "nickname": "karlos",
            "height_cm": 168,
            "birth_date": "1984-03-09",
            "gender": "male",
            "timezone": "America/Guayaquil",
            "units": "metric",
            "weight_kg": 75.2,
            "max_hr": 190,
        },
    )
    assert onboarding.status_code == 200
    assert onboarding.json()["onboarding_required"] is False
    assert onboarding.json()["current_weight_kg"] == 75.2

    weight = client.post(
        "/profile/weight",
        json={
            "measured_on": today.isoformat(),
            "weight_kg": 74.5,
            "body_fat_pct": 18.4,
            "muscle_mass_kg": 58.1,
            "visceral_fat": 7,
        },
    )
    assert weight.status_code == 201
    assert weight.json()["muscle_mass_kg"] == 58.1
    assert client.get("/profile/weight").json()[0]["weight_kg"] == 74.5

    applied = client.post(
        "/profile/apply-import",
        json={"height_cm": 169, "weight_kg": 74.0},
    )
    assert applied.status_code == 200
    assert applied.json()["height_cm"] == 169
    assert applied.json()["current_weight_kg"] == 74.0

    health = client.get("/profile/health?offset=0&limit=10")
    assert health.status_code == 200
    assert health.json()["total"] == 0
    assert health.json()["has_more"] is False
    assert client.get("/profile/history?days=30").status_code == 200


def test_training_preferences_api(client) -> None:
    onboarding = client.post(
        "/profile/onboarding",
        json={
            "nickname": "karlos",
            "height_cm": 168,
            "birth_date": "1984-03-09",
            "gender": "male",
            "weight_kg": 75.2,
        },
    )
    assert onboarding.status_code == 200
    assert onboarding.json()["training_preferences"] is None

    saved = client.patch(
        "/profile",
        json={
            "training_preferences": {
                "available_weekdays": [4, 0, 2],
                "max_session_minutes": 60,
                "equipment": ["gym", "dumbbells"],
                "preferred_sports": ["running", "strength"],
                "notes": "  Molestia leve en rodilla; no es diagnóstico.  ",
            }
        },
    )
    assert saved.status_code == 200
    assert saved.json()["training_preferences"] == {
        "available_weekdays": [0, 2, 4],
        "max_session_minutes": 60,
        "equipment": ["gym", "dumbbells"],
        "preferred_sports": ["running", "strength"],
        "notes": "Molestia leve en rodilla; no es diagnóstico.",
    }

    reloaded = client.get("/profile").json()["training_preferences"]
    assert reloaded["available_weekdays"] == [0, 2, 4]
    assert reloaded["max_session_minutes"] == 60


def test_training_preferences_validation(client) -> None:
    client.post(
        "/profile/onboarding",
        json={
            "nickname": "karlos",
            "height_cm": 168,
            "birth_date": "1984-03-09",
            "gender": "male",
            "weight_kg": 75.2,
        },
    )

    def patch(**preferences):
        return client.patch("/profile", json={"training_preferences": preferences})

    assert patch(available_weekdays=[1, 1]).status_code == 422
    assert patch(available_weekdays=[7]).status_code == 422
    assert patch(max_session_minutes=0).status_code == 422
    assert patch(max_session_minutes=301).status_code == 422
    assert patch(equipment=["piscina"]).status_code == 422
    assert patch(preferred_sports=["yoga"]).status_code == 422
    assert patch(notes="x" * 2001).status_code == 422

    assert patch(max_session_minutes=1, notes="x" * 2000).status_code == 200
    assert patch(max_session_minutes=300).status_code == 200
    assert patch(max_session_minutes=None, notes="   ").json()[
        "training_preferences"
    ]["notes"] is None
    assert client.get("/profile").json()["training_preferences"]["notes"] is None
