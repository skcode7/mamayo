from __future__ import annotations

from datetime import UTC, datetime

from app.models import Activity, ActivityFitMetrics


def seed_activity(session) -> Activity:
    row = Activity(
        external_id="fit-1",
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        duration_seconds=600,
        distance_meters=2000,
        avg_hr=140,
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_fit_metrics_endpoint_returns_aggregates(client, session) -> None:
    activity = seed_activity(session)
    session.add(
        ActivityFitMetrics(
            activity_id=activity.id,
            status="parsed",
            parser_version=1,
            summary={"distance_meters": 2000.0, "avg_hr": 140},
            laps=[{"message_index": 0, "distance_meters": 1000.0}],
            sets=[{"set_type": "active", "category": "deadlift"}],
            splits=[{"index": 1, "distance_meters": 1000.0}],
            structure={"blocks": []},
        )
    )
    session.commit()

    response = client.get(f"/activities/{activity.id}/fit-metrics")

    assert response.status_code == 200
    body = response.json()
    assert body["summary"]["distance_meters"] == 2000.0
    assert body["laps"][0]["distance_meters"] == 1000.0
    assert body["sets"][0]["category"] == "deadlift"
    assert body["splits"][0]["index"] == 1
    assert "raw" not in body
    assert "s3_key" not in body
    assert "records" not in body


def test_fit_metrics_endpoint_404_without_metrics(client, session) -> None:
    activity = seed_activity(session)

    response = client.get(f"/activities/{activity.id}/fit-metrics")

    assert response.status_code == 404
    assert "Métricas FIT no disponibles" in response.json()["detail"]


def test_fit_metrics_endpoint_404_for_failed_parse(client, session) -> None:
    activity = seed_activity(session)
    session.add(
        ActivityFitMetrics(
            activity_id=activity.id,
            status="failed",
            parser_version=1,
            error="FIT inválido",
        )
    )
    session.commit()

    response = client.get(f"/activities/{activity.id}/fit-metrics")

    assert response.status_code == 404


def test_fit_metrics_endpoint_404_for_missing_activity(client) -> None:
    response = client.get("/activities/999/fit-metrics")

    assert response.status_code == 404
    assert "Actividad no encontrada" in response.json()["detail"]
