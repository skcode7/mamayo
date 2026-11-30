from __future__ import annotations

from datetime import UTC, datetime

from app.competitions.parser import normalize_name
from app.competitions.repository import CompetitionRepository
from app.sports.base import ActivityRecord
from app.sports.repository import ActivityRepository, RawPayloadRepository


def seed_activity(session, day: datetime, sport_type: int = 100):
    raw = RawPayloadRepository(session).create(
        tool_name="querySportRecords", scope="activities", payload={}, sync_run_id=None
    )
    activity, _ = ActivityRepository(session).upsert(
        ActivityRecord(
            external_id=f"a-{day.date()}",
            sport_type=sport_type,
            sport_name="Outdoor Run",
            location="Quito",
            started_at=day,
            ended_at=day,
            duration_seconds=3600,
            distance_meters=10000,
            avg_pace_seconds_per_km=360,
            avg_hr=140,
            calories=600,
            sets=None,
        ),
        raw_payload_id=raw.id,
    )
    return activity


def seed_competition(session, day: str = "2024-05-05"):
    from app.competitions.parser import CompetitionInput
    from datetime import date

    repo = CompetitionRepository(session)
    row, _ = repo.upsert(
        CompetitionInput(
            date=date.fromisoformat(day),
            name="Media Maratón",
            normalized_name=normalize_name("Media Maratón"),
            discipline="running",
            distance_meters=21098,
            official_time_seconds=5720,
            pace_seconds_per_km=271,
            overall_position=120,
            category_position=15,
            category="M40",
            location="Quito",
            event_url=None,
            notes=None,
        )
    )
    return row


def test_create_and_list(client) -> None:
    response = client.post(
        "/competitions",
        json={
            "date": "2024-05-05",
            "name": "Media Maratón",
            "discipline": "running",
            "distance_meters": 21098,
            "official_time_seconds": 5720,
        },
    )
    assert response.status_code == 201
    assert response.json()["pace_seconds_per_km"] == 271

    listing = client.get("/competitions?limit=10").json()
    assert listing["total"] == 1


def test_update_and_delete(session, client) -> None:
    row = seed_competition(session)

    response = client.patch(
        f"/competitions/{row.id}", json={"notes": "Buena carrera"}
    )
    assert response.status_code == 200
    assert response.json()["notes"] == "Buena carrera"

    assert client.delete(f"/competitions/{row.id}").status_code == 204
    assert client.get(f"/competitions/{row.id}").status_code == 404


def test_import_csv(client) -> None:
    csv = (
        "date,name,discipline,distance_km,time\n"
        "2024-05-05,Media Maratón,running,21.0975,1:35:20\n"
        "2023-11-12,Carrera del Parque,trail,10,45:30\n"
        "2022-13-40,Carrera Fecha Mala,running,10,45:00\n"
    )
    response = client.post(
        "/competitions/import",
        files={"file": ("competitions.csv", csv, "text/csv")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["created"] == 2
    assert body["skipped"] == 1
    assert body["errors"][0]["line"] == 4

    again = client.post(
        "/competitions/import",
        files={"file": ("competitions.csv", csv, "text/csv")},
    )
    assert again.json()["created"] == 0
    assert again.json()["updated"] == 2


def test_link_activity(session, client) -> None:
    row = seed_competition(session)
    activity = seed_activity(session, datetime(2024, 5, 5, 7, 0, tzinfo=UTC))

    response = client.post(
        f"/competitions/{row.id}/link", json={"activity_id": activity.id}
    )
    assert response.status_code == 200
    assert response.json()["activity_id"] == activity.id

    unlink = client.delete(f"/competitions/{row.id}/link")
    assert unlink.status_code == 200
    assert unlink.json()["activity_id"] is None


def test_link_rejects_wrong_date(session, client) -> None:
    row = seed_competition(session)
    activity = seed_activity(session, datetime(2024, 1, 1, 7, 0, tzinfo=UTC))

    response = client.post(
        f"/competitions/{row.id}/link", json={"activity_id": activity.id}
    )
    assert response.status_code == 422
