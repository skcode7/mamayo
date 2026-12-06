from __future__ import annotations

from datetime import UTC, datetime, timedelta

import fitdecode
import pytest

from app.sports import fit_metrics


class FakeField:
    def __init__(self, name, value, units=None, def_num=0):
        self.name = name
        self.value = value
        self.units = units
        self.def_num = def_num


class FakeFrame:
    def __init__(self, name, fields):
        self.name = name
        self.fields = [FakeField(*field) if isinstance(field, tuple) else field for field in fields]
        self.frame_type = fitdecode.FIT_FRAME_DATA


class FakeReader:
    def __init__(self, frames):
        self.frames = frames

    def __enter__(self):
        return iter(self.frames)

    def __exit__(self, *args):
        return False


def install(monkeypatch, frames):
    monkeypatch.setattr(
        fit_metrics.fitdecode,
        "FitReader",
        lambda *args, **kwargs: FakeReader(frames),
    )
    return fit_metrics.parse_fit_bytes(b"fit")


def field(name, value, units=None):
    return FakeField(name, value, units)


def session(sport: str, **values):
    fields = [field("sport", sport)]
    fields.extend(field(name, value) for name, value in values.items())
    return FakeFrame("session", fields)


def lap(message_index: int, **values):
    fields = [field("message_index", message_index)]
    fields.extend(field(name, value) for name, value in values.items())
    return FakeFrame("lap", fields)


def record(timestamp: datetime, **values):
    fields = [field("timestamp", timestamp)]
    fields.extend(field(name, value) for name, value in values.items())
    return FakeFrame("record", fields)


def event(timestamp: datetime, event_type: str):
    return FakeFrame(
        "event",
        [field("timestamp", timestamp), field("event", "timer"), field("event_type", event_type)],
    )


def test_running_summary_laps_and_splits(monkeypatch) -> None:
    start = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
    frames = [
        session(
            "running",
            total_timer_time=600.0,
            total_elapsed_time=660.0,
            total_distance=2000.0,
            enhanced_avg_speed=3.333,
            enhanced_max_speed=4.0,
            avg_heart_rate=140,
            max_heart_rate=160,
            total_calories=200,
            avg_temperature=20,
            total_ascent=10,
            total_descent=5,
            avg_running_cadence=85,
            max_running_cadence=90,
            avg_step_length=900,
            avg_power=200,
        ),
        lap(
            0,
            total_timer_time=300.0,
            total_distance=1000.0,
            enhanced_avg_speed=3.333,
            avg_heart_rate=130,
            max_heart_rate=150,
            total_ascent=5,
            total_descent=2,
            avg_running_cadence=84,
            avg_step_length=880,
            avg_power=190,
        ),
        lap(
            1,
            total_timer_time=300.0,
            total_distance=1000.0,
            enhanced_avg_speed=3.333,
            avg_heart_rate=150,
            max_heart_rate=160,
            total_ascent=5,
            total_descent=3,
            avg_running_cadence=86,
            avg_step_length=920,
            avg_power=210,
        ),
        *[
            record(
                start + timedelta(seconds=150 * index),
                distance=500.0 * index,
                enhanced_speed=3.333,
                heart_rate=120 + index * 8,
                enhanced_altitude=10.0 + index,
                cadence=82 + index,
                power=190 + index * 5,
            )
            for index in range(5)
        ],
        event(start, "start"),
        event(start + timedelta(seconds=60), "stop_all"),
        event(start + timedelta(seconds=90), "start"),
        event(start + timedelta(seconds=600), "stop_all"),
    ]
    parsed = install(monkeypatch, frames)

    assert parsed.summary["sport"] == "running"
    assert parsed.summary["distance_meters"] == 2000.0
    assert parsed.summary["cadence"] == 170.0
    assert parsed.summary["max_cadence"] == 180.0
    assert parsed.summary["pause_count"] == 1
    assert parsed.summary["pause_seconds"] == 30.0
    assert parsed.summary["hr_drift_bpm"] is not None
    assert len(parsed.laps) == 2
    assert len(parsed.splits) == 2
    assert parsed.splits[0]["pace_seconds_per_km"] == 300.0
    assert parsed.splits[0]["max_cadence"] == 168.0
    assert parsed.sets == []


def test_strength_sets_blocks_and_volume(monkeypatch) -> None:
    start = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    frames = [
        session(
            "training",
            sub_sport="strength_training",
            total_timer_time=600.0,
            total_elapsed_time=660.0,
            total_calories=200,
            avg_heart_rate=95,
            max_heart_rate=120,
            avg_temperature=28,
        ),
        *[
            lap(
                index,
                total_timer_time=60.0,
                avg_heart_rate=90 + index,
                max_heart_rate=100 + index,
            )
            for index in range(5)
        ],
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 0),
                ("duration", 120.0),
                ("repetitions", 10),
                ("category", "total_body"),
            ],
        ),
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 1),
                ("duration", 60.0),
                ("repetitions", 10),
                ("weight", 10.0),
                ("category", "deadlift"),
                ("category_subtype", 0),
            ],
        ),
        FakeFrame(
            "set",
            [
                ("set_type", "rest"),
                ("message_index", 2),
                ("duration", 30.0),
            ],
        ),
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 3),
                ("duration", 60.0),
                ("repetitions", 8),
                ("weight", 20.0),
                ("category", "squat"),
                ("category_subtype", 61),
            ],
        ),
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 4),
                ("duration", 100.0),
                ("repetitions", 5),
                ("category", "total_body"),
            ],
        ),
        record(start, heart_rate=95),
    ]
    parsed = install(monkeypatch, frames)

    assert parsed.summary["work_sets"] == 2
    assert parsed.summary["rest_sets"] == 1
    assert parsed.summary["work_seconds"] == 120.0
    assert parsed.summary["block_seconds"] == 220.0
    assert parsed.summary["total_reps"] == 18
    assert parsed.summary["external_volume_kg"] == 260.0
    assert parsed.summary["beyond_sets_seconds"] == 60.0
    assert parsed.structure == {
        "blocks": [
            {"type": "inicio", "seconds": 120.0},
            {"type": "fin", "seconds": 100.0},
        ]
    }
    assert [row["block"] for row in parsed.sets] == [
        "inicio",
        "trabajo",
        None,
        "trabajo",
        "fin",
    ]
    assert parsed.sets[1]["exercise"] == "barbell_deadlift"


def test_strength_missing_subtype_and_bodyweight(monkeypatch) -> None:
    frames = [
        session("training", sub_sport="strength_training"),
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 0),
                ("duration", 30.0),
                ("repetitions", 10),
                ("category", "push_up"),
            ],
        ),
        FakeFrame(
            "set",
            [
                ("set_type", "active"),
                ("message_index", 1),
                ("duration", 30.0),
                ("repetitions", 0),
                ("category", "plank"),
                ("category_subtype", 43),
            ],
        ),
    ]
    parsed = install(monkeypatch, frames)

    assert parsed.sets[0]["exercise"] is None
    assert parsed.sets[0]["weight_kg"] is None
    assert parsed.sets[1]["exercise"] == "plank"


def test_gym_cardio_has_no_distance_or_splits(monkeypatch) -> None:
    frames = [
        session(
            "generic",
            total_timer_time=1800.0,
            total_elapsed_time=1800.0,
            total_calories=100,
            avg_heart_rate=80,
            max_heart_rate=100,
            avg_temperature=30,
        ),
        lap(0, total_timer_time=1800.0, avg_heart_rate=80, max_heart_rate=100),
        record(datetime(2026, 12, 1, 10, 0, tzinfo=UTC), heart_rate=80),
    ]
    parsed = install(monkeypatch, frames)

    assert parsed.summary["distance_meters"] is None
    assert parsed.summary["pace_seconds_per_km"] is None
    assert parsed.summary["cadence"] is None
    assert parsed.laps[0]["distance_meters"] is None
    assert parsed.splits == []
    assert parsed.series == {
        "heart_rate_minutes": [
            {
                "at": "2026-12-01T10:00:00+00:00",
                "samples": 1,
                "avg": 80.0,
                "min": 80,
                "max": 80,
            }
        ]
    }


def test_heart_rate_series_buckets_by_minute(monkeypatch) -> None:
    start = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    frames = [
        session("generic", total_timer_time=1800.0),
        record(start, heart_rate=80),
        record(start + timedelta(seconds=30), heart_rate=90),
        record(start + timedelta(minutes=1), heart_rate=100),
        record(start + timedelta(minutes=1, seconds=20), heart_rate=110),
        record(start + timedelta(minutes=2)),
    ]
    parsed = install(monkeypatch, frames)

    minutes = parsed.series["heart_rate_minutes"]
    assert len(minutes) == 2
    assert minutes[0] == {
        "at": "2026-12-01T10:00:00+00:00",
        "samples": 2,
        "avg": 85.0,
        "min": 80,
        "max": 90,
    }
    assert minutes[1] == {
        "at": "2026-12-01T10:01:00+00:00",
        "samples": 2,
        "avg": 105.0,
        "min": 100,
        "max": 110,
    }


def test_heart_rate_series_is_empty_without_heart_rate(monkeypatch) -> None:
    parsed = install(monkeypatch, [session("generic", total_timer_time=600.0)])

    assert parsed.series == {"heart_rate_minutes": []}


def test_cycling_splits_use_five_kilometres(monkeypatch) -> None:
    start = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
    frames = [
        session(
            "cycling",
            total_timer_time=1200.0,
            total_elapsed_time=1200.0,
            total_distance=10000.0,
            enhanced_avg_speed=8.333,
            enhanced_max_speed=10.0,
            avg_heart_rate=130,
            max_heart_rate=150,
            avg_cadence=80,
            avg_power=200,
            total_ascent=50,
            total_descent=50,
        ),
        *[
            record(
                start + timedelta(seconds=300 * index),
                distance=2500.0 * index,
                enhanced_speed=8.333,
                heart_rate=120 + index * 5,
                cadence=80,
                power=200,
            )
            for index in range(5)
        ],
    ]
    parsed = install(monkeypatch, frames)

    assert parsed.summary["cadence_unit"] == "rpm"
    assert len(parsed.splits) == 2
    assert parsed.splits[0]["distance_meters"] == 5000.0
    assert parsed.splits[0]["cadence_unit"] == "rpm"


def test_invalid_fit_raises(monkeypatch) -> None:
    class BrokenReader:
        def __init__(self, *args, **kwargs):
            raise ValueError("fit inválido")

    monkeypatch.setattr(fit_metrics.fitdecode, "FitReader", BrokenReader)
    with pytest.raises(ValueError):
        fit_metrics.parse_fit_bytes(b"bad")
