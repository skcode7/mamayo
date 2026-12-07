from __future__ import annotations

import json
from datetime import UTC, datetime, time, timedelta

from app.models import (
    Activity,
    Competition,
    HealthDaily,
    ScheduledWorkout,
    TrainingPlan,
)
from app.time import DEFAULT_TIMEZONE, local_date


def test_summary_defaults_and_empty_database(client) -> None:
    response = client.get("/dashboard/summary")
    assert response.status_code == 200
    body = response.json()

    assert body["period"]["days"] == 28
    assert "from" in body["period"]
    assert "to" in body["period"]
    assert body["activities"]["count"] == 0
    assert body["activities"]["avg_pace_seconds_per_km"] is None
    assert body["activities"]["by_sport"] == []
    assert body["activities"]["recent"] == []
    assert body["health"]["latest"] is None
    assert all(value is None for value in body["health"]["averages"].values())
    assert body["training"]["active_plan"] is None
    assert body["training"]["upcoming"] == []
    assert body["competitions"]["recent"] == []
    assert body["generated_at"]


def test_summary_rejects_invalid_days(client) -> None:
    assert client.get("/dashboard/summary?days=0").status_code == 422
    assert client.get("/dashboard/summary?days=91").status_code == 422


def test_summary_route_is_in_openapi(client) -> None:
    spec = client.get("/openapi.json").json()
    assert "/dashboard/summary" in spec["paths"]


def test_summary_with_data_hides_sensitive_fields(session, client) -> None:
    today = local_date(DEFAULT_TIMEZONE)
    session.add_all(
        [
            Activity(
                external_id="dash-1",
                sport_type=100,
                sport_name="Outdoor Run",
                started_at=datetime.combine(today, time(hour=12), tzinfo=UTC),
                distance_meters=10000,
                duration_seconds=3600,
                avg_hr=150,
            ),
            HealthDaily(
                date=today,
                hrv_avg_ms=55,
                resting_hr=48,
                sleep_total_minutes=450,
                sleep_score=80,
                recovery_pct=75,
                stress_avg=18,
            ),
            TrainingPlan(
                external_id="plan-1",
                name="Plan activo",
                status="In progress",
                start_date=today - timedelta(days=5),
                end_date=today + timedelta(days=20),
                weeks=4,
            ),
            ScheduledWorkout(
                external_key="next",
                date=today + timedelta(days=1),
                name="Sesion siguiente",
                sport_type=4,
            ),
            Competition(
                date=today - timedelta(days=10),
                name="Carrera",
                normalized_name="carrera",
                discipline="running",
                distance_meters=10000,
                official_time_seconds=3600,
                pace_seconds_per_km=360,
            ),
        ]
    )
    session.commit()

    response = client.get("/dashboard/summary?days=7")
    assert response.status_code == 200
    body = response.json()

    assert body["period"]["days"] == 7
    assert body["activities"]["count"] == 1
    assert body["activities"]["distance_meters"] == 10000
    assert body["activities"]["avg_pace_seconds_per_km"] == 360
    assert body["health"]["latest"]["date"] == today.isoformat()
    assert body["training"]["active_plan"]["name"] == "Plan activo"
    assert body["training"]["upcoming"][0]["name"] == "Sesion siguiente"
    assert body["competitions"]["recent"][0]["name"] == "Carrera"

    payload = json.dumps(body)
    assert "raw_payload_id" not in payload
    assert "s3_key" not in payload
    assert "signed_url" not in payload
