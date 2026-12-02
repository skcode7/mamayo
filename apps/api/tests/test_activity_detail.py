from __future__ import annotations

from app.sports.detail import detail_payload, parse_activity_detail

RUNNING = """🏃 Outdoor Run Activity Details
========================================

Workout Time: 1:28:16
Distance: 13.50 km
Total Time: 1:44:31
Average Pace: 6:32 /km
Moving Average Pace: 6:23 /km
Adjusted Pace: 6:28 /km
Best Kilometer: 6:03 /km
Average Heart Rate: 149 bpm
Average Cadence: 167 spm
Average Stride Length: 0.92 m
Average Power: 203 W
Elevation Gain / Loss: 103 m / 106 m
Calories: 1046 kcal
Training Load: 257
Aerobic TE: 4.1
Anaerobic TE: 2.8
Training Focus: Base
Performance: Normal
Perceived Effort: Somewhat Tired"""

STRENGTH = """🏋️ Strength Activity Details
========================================

Workout Time: 27:02
Total Time: 31:29
Sets: 11
Average Heart Rate: 93 bpm
Calories: 189 kcal
Training Load: 1
Aerobic TE: 0.1
Anaerobic TE: 0.0
Perceived Effort: Easy"""


def test_parse_running_detail() -> None:
    parsed = parse_activity_detail(RUNNING)

    assert parsed["workout_time_seconds"] == 5296
    assert parsed["total_time_seconds"] == 6271
    assert parsed["distance_meters"] == 13500
    assert parsed["average_pace_seconds_per_km"] == 392
    assert parsed["best_kilometer_seconds_per_km"] == 363
    assert parsed["average_hr"] == 149
    assert parsed["average_cadence"] == 167
    assert parsed["average_stride_m"] == 0.92
    assert parsed["average_power_w"] == 203
    assert parsed["elevation_gain_m"] == 103
    assert parsed["elevation_loss_m"] == 106
    assert parsed["calories"] == 1046
    assert parsed["training_load"] == 257.0
    assert parsed["aerobic_te"] == 4.1
    assert parsed["anaerobic_te"] == 2.8
    assert parsed["training_focus"] == "Base"
    assert parsed["performance"] == "Normal"
    assert parsed["perceived_effort"] == "Somewhat Tired"


def test_parse_strength_detail_and_missing_fields() -> None:
    parsed = parse_activity_detail(STRENGTH)

    assert parsed["workout_time_seconds"] == 1622
    assert parsed["total_time_seconds"] == 1889
    assert parsed["sets"] == 11
    assert parsed["perceived_effort"] == "Easy"
    assert parsed["distance_meters"] is None
    assert parsed["training_focus"] is None
    assert parsed["performance"] is None
    assert parsed["elevation_gain_m"] is None


def test_detail_payload_keeps_raw_and_timestamp() -> None:
    payload = detail_payload(STRENGTH)

    assert payload["parsed"]["perceived_effort"] == "Easy"
    assert payload["raw"] == STRENGTH
    assert payload["fetched_at"]
