from __future__ import annotations

from datetime import UTC, datetime

from app.models import Activity


def seed_activity(session, external_id: str = "a-1") -> Activity:
    row = Activity(
        external_id=external_id,
        sport_type=100,
        sport_name="Outdoor Run",
        started_at=datetime(2026, 11, 29, 12, 0, tzinfo=UTC),
    )
    session.add(row)
    session.commit()
    session.refresh(row)
    return row


def test_notes_router_crud(session, client) -> None:
    activity = seed_activity(session)

    created = client.post(
        f"/activities/{activity.id}/notes", json={"content": "  Buena sesión  "}
    )
    assert created.status_code == 201
    assert created.json()["content"] == "Buena sesión"
    note_id = created.json()["id"]

    listing = client.get(f"/activities/{activity.id}/notes")
    assert listing.status_code == 200
    assert listing.json()["total"] == 1

    updated = client.patch(
        f"/activities/{activity.id}/notes/{note_id}",
        json={"content": "Sesión actualizada"},
    )
    assert updated.status_code == 200
    assert updated.json()["content"] == "Sesión actualizada"

    assert client.delete(f"/activities/{activity.id}/notes/{note_id}").status_code == 204
    assert client.get(f"/activities/{activity.id}/notes").json()["total"] == 0


def test_notes_require_active_activity(session, client) -> None:
    activity = seed_activity(session)
    activity.deleted_at = datetime.now(UTC)
    session.commit()

    assert client.get(f"/activities/{activity.id}/notes").status_code == 404
    assert (
        client.post(
            f"/activities/{activity.id}/notes", json={"content": "nota"}
        ).status_code
        == 404
    )
    assert client.get("/activities/999/notes").status_code == 404


def test_note_must_belong_to_activity(session, client) -> None:
    first = seed_activity(session, "a-1")
    second = seed_activity(session, "a-2")
    note = client.post(
        f"/activities/{first.id}/notes", json={"content": "nota"}
    ).json()

    response = client.patch(
        f"/activities/{second.id}/notes/{note['id']}",
        json={"content": "otra"},
    )
    assert response.status_code == 404


def test_blank_note_is_rejected(session, client) -> None:
    activity = seed_activity(session)
    response = client.post(
        f"/activities/{activity.id}/notes", json={"content": "   "}
    )
    assert response.status_code == 422
