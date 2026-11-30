from __future__ import annotations

from datetime import date

from app.competitions.parser import normalize_name, parse_csv

CSV = """date,name,discipline,distance_km,time,pace,overall_position,category_position,category,location,event_url,notes
2024-05-05,Media Maratón de Quito,running,21.0975,1:35:20,,120,15,M40,Quito,https://example.com, Buenas sensaciones
2023-11-12,Carrera del Parque,trail,10,45:30,,50,,,,
2022-13-40,Carrera Fecha Mala,running,10,45:00,,1,,,,
"""


def test_normalize_name() -> None:
    assert normalize_name("Media  Maratón de QUITO") == "media maraton de quito"


def test_parse_csv_valid_and_invalid() -> None:
    result = parse_csv(CSV)
    assert len(result.rows) == 2
    assert len(result.errors) == 1
    assert result.errors[0].line == 4

    first = result.rows[0]
    assert first.date == date(2024, 5, 5)
    assert first.distance_meters == 21098
    assert first.official_time_seconds == 1 * 3600 + 35 * 60 + 20
    assert first.pace_seconds_per_km == round((1 * 3600 + 35 * 60 + 20) / 21.098)
    assert first.overall_position == 120
    assert first.category == "M40"


def test_missing_required_headers() -> None:
    result = parse_csv("name,distance_km\nCarrera,10\n")
    assert result.rows == []
    assert result.errors
