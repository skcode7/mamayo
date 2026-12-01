from __future__ import annotations

from app.models import WeeklyRunningGoal


def test_get_without_goal(client) -> None:
    response = client.get("/goals/weekly-running")
    assert response.status_code == 200
    body = response.json()

    assert body["target_distance_meters"] is None
    assert "from" in body["current_week"]
    assert "to" in body["current_week"]
    assert body["current_week"]["distance_meters"] == 0
    assert body["previous_week"]["distance_meters"] == 0
    assert body["updated_at"] is None


def test_put_creates_and_updates_same_week(session, client) -> None:
    first = client.put(
        "/goals/weekly-running", json={"target_distance_meters": 40000}
    )
    assert first.status_code == 200
    assert first.json()["target_distance_meters"] == 40000

    second = client.put(
        "/goals/weekly-running", json={"target_distance_meters": 45000}
    )
    assert second.status_code == 200
    assert second.json()["target_distance_meters"] == 45000
    assert session.query(WeeklyRunningGoal).count() == 1


def test_put_rejects_invalid_targets(client) -> None:
    for target in (0, -1, 1_000_001):
        response = client.put(
            "/goals/weekly-running", json={"target_distance_meters": target}
        )
        assert response.status_code == 422


def test_dashboard_includes_weekly_goal(client) -> None:
    client.put("/goals/weekly-running", json={"target_distance_meters": 40000})

    response = client.get("/dashboard/summary?days=7")
    assert response.status_code == 200
    weekly_goal = response.json()["weekly_goal"]

    assert weekly_goal["target_distance_meters"] == 40000
    assert weekly_goal["current_week"]["distance_meters"] == 0
    assert "from" in weekly_goal["previous_week"]
