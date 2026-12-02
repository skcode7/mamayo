from __future__ import annotations

from datetime import UTC, datetime

from app.analysis.prompt import build_prompt
from app.models import Activity, ActivityFitMetrics


def activity(kind: str) -> Activity:
    names = {
        "running": "Outdoor Run",
        "strength": "Strength",
        "cycling": "Outdoor Cycling",
        "gym": "Gym Cardio",
        "generic": "Swimming",
    }
    return Activity(
        external_id="a-1",
        sport_type=100,
        sport_name=names[kind],
        location=f"Sesión {kind}",
        started_at=datetime(2026, 12, 1, 10, 0, tzinfo=UTC),
        duration_seconds=600,
        distance_meters=2000 if kind in {"running", "cycling"} else None,
        avg_hr=140,
        calories=200,
        coros_detail={
            "parsed": {
                "perceived_effort": "Moderate",
                "training_load": 20.0,
                "aerobic_te": 2.5,
                "anaerobic_te": 0.5,
                "training_focus": "Base",
                "performance": "Normal",
            },
            "raw": "texto crudo",
            "fetched_at": "2026-12-01T10:00:00+00:00",
        },
    )


def metrics(name: str) -> ActivityFitMetrics:
    summary = {
        "sport": "swimming" if name == "generic" else name,
        "distance_meters": 2000.0 if name in {"running", "cycling"} else None,
        "timer_seconds": 600.0,
        "elapsed_seconds": 660.0,
        "pace_seconds_per_km": 300.0 if name == "running" else None,
        "avg_speed_kmh": 30.0 if name == "cycling" else None,
        "max_speed_kmh": 35.0 if name == "cycling" else None,
        "avg_hr": 140,
        "max_hr": 160,
        "calories": 200,
        "temperature_c": 20,
        "ascent_m": 10 if name in {"running", "cycling"} else None,
        "descent_m": 5 if name in {"running", "cycling"} else None,
        "cadence": 166.0 if name == "running" else 85.0 if name == "cycling" else None,
        "cadence_unit": "spm" if name == "running" else "rpm" if name == "cycling" else None,
        "stride_length_m": 0.9 if name == "running" else None,
        "power_w": 200 if name in {"running", "cycling"} else None,
        "pause_count": 1 if name in {"running", "cycling"} else 0,
        "pause_seconds": 30.0 if name in {"running", "cycling"} else 0.0,
        "longest_pause_seconds": 30.0 if name in {"running", "cycling"} else 0.0,
        "hr_drift_bpm": 5.0 if name == "running" else None,
        "pace_p10_s_km": 280.0 if name == "running" else None,
        "pace_p50_s_km": 300.0 if name == "running" else None,
        "pace_p90_s_km": 320.0 if name == "running" else None,
    }
    if name == "strength":
        summary.update(
            {
                "work_sets": 2,
                "rest_sets": 1,
                "work_seconds": 120.0,
                "rest_seconds": 30.0,
                "work_rest_ratio": 4.0,
                "total_reps": 18,
                "external_volume_kg": 260.0,
                "block_seconds": 220.0,
                "beyond_sets_seconds": 60.0,
            }
        )
    laps = [
        {
            "message_index": 0,
            "distance_meters": 1000.0,
            "duration_seconds": 300.0,
            "pace_seconds_per_km": 300.0,
            "speed_kmh": 30.0,
            "avg_hr": 130,
            "max_hr": 150,
            "ascent_m": 5,
            "descent_m": 2,
            "cadence": 166.0,
            "cadence_unit": "spm",
            "power_w": 190,
        },
        {
            "message_index": 1,
            "distance_meters": 1000.0,
            "duration_seconds": 300.0,
            "pace_seconds_per_km": 300.0,
            "speed_kmh": 30.0,
            "avg_hr": 150,
            "max_hr": 160,
            "ascent_m": 5,
            "descent_m": 3,
            "cadence": 166.0,
            "cadence_unit": "spm",
            "power_w": 210,
        },
    ]
    splits = [
        {
            "index": 1,
            "distance_meters": 1000.0,
            "duration_seconds": 300.0,
            "pace_seconds_per_km": 300.0,
            "speed_kmh": 30.0,
            "avg_hr": 140,
            "max_hr": 150,
            "ascent_m": 5,
            "descent_m": 2,
            "cadence": 166.0,
            "cadence_unit": "spm",
            "power_w": 200,
        }
    ]
    sets = []
    if name == "strength":
        sets = [
            {"set_type": "active", "category": "total_body", "duration_seconds": 120.0, "repetitions": 10, "block": "inicio"},
            {"set_type": "active", "category": "deadlift", "exercise": "barbell_deadlift", "duration_seconds": 60.0, "repetitions": 10, "weight_kg": 10.0, "volume_kg": 100.0, "rest_after_seconds": 30.0, "avg_hr": 95, "max_hr": 110, "block": "trabajo"},
            {"set_type": "rest", "duration_seconds": 30.0, "block": None},
            {"set_type": "active", "category": "squat", "exercise": "squat", "duration_seconds": 60.0, "repetitions": 8, "weight_kg": 20.0, "volume_kg": 160.0, "rest_after_seconds": None, "avg_hr": 100, "max_hr": 120, "block": "trabajo"},
            {"set_type": "active", "category": "total_body", "duration_seconds": 100.0, "repetitions": 5, "block": "fin"},
        ]
    return ActivityFitMetrics(
        activity_id=1,
        status="parsed",
        parser_version=1,
        summary=summary,
        laps=laps,
        sets=sets,
        splits=splits,
        structure={
            "blocks": [
                {"type": "inicio", "seconds": 120.0},
                {"type": "fin", "seconds": 100.0},
            ]
        }
        if name == "strength"
        else {"blocks": []},
    )


def test_running_prompt_has_laps_splits_and_pauses() -> None:
    prompt = build_prompt(activity("running"), ["Me sentí bien."], metrics("running"))

    assert prompt.startswith("Analiza esta salida de running.")
    assert "13,50 km" not in prompt  # el resumen de prueba usa 2000 m
    assert "2,00 km" in prompt
    assert "Pausas: 1, 0:30 en total" in prompt
    assert "Deriva de FC: 5 ppm" in prompt
    assert "Laps:" in prompt
    assert "Splits de 1 km:" in prompt
    assert "Esfuerzo percibido: Moderate" in prompt
    assert "Me sentí bien." in prompt
    assert "No repitas todos los números" in prompt


def test_strength_prompt_has_exercises_volume_and_blocks() -> None:
    prompt = build_prompt(activity("strength"), [], metrics("strength"))

    assert prompt.startswith("Analiza esta sesión de fuerza.")
    assert "Series de trabajo: 2; descansos: 1" in prompt
    assert "134" not in prompt
    assert "18 repeticiones" in prompt
    assert "260 kg·rep" in prompt
    assert "Bloques de cuerpo completo: 2:00 al inicio y 1:40 al final" in prompt
    assert "Fuera de series: 1:00" in prompt
    assert "Peso muerto" in prompt
    assert "Sentadilla" in prompt
    assert "Ejercicios:" in prompt


def test_cycling_prompt_uses_speed_and_splits() -> None:
    prompt = build_prompt(activity("cycling"), [], metrics("cycling"))

    assert prompt.startswith("Analiza esta salida en bicicleta.")
    assert "Velocidad: media 30,0 km/h; máxima 35,0 km/h" in prompt
    assert "Splits de 5 km:" in prompt
    assert "85 rpm" in prompt


def test_gym_prompt_omits_missing_metrics() -> None:
    prompt = build_prompt(activity("gym"), [], metrics("gym"))

    assert prompt.startswith("Analiza esta sesión de gym cardio.")
    assert "No hay distancia, ritmo, cadencia ni potencia registrados." in prompt
    assert "Distancia:" not in prompt
    assert "Ritmo:" not in prompt


def test_generic_prompt_uses_summary() -> None:
    prompt = build_prompt(activity("generic"), [], metrics("generic"))

    assert prompt.startswith("Analiza esta actividad de entrenamiento.")
    assert "No hay un bloque específico para este deporte." in prompt
    assert "Laps:" not in prompt


def test_prompt_without_metrics_stays_basic() -> None:
    prompt = build_prompt(activity("running"), [], None)

    assert "Métricas FIT: no disponibles." in prompt
    assert "Laps:" not in prompt
    assert "Splits de 1 km:" not in prompt
    assert "No des diagnóstico médico ni inventes datos." in prompt


def test_prompt_does_not_include_raw_data_or_ids() -> None:
    prompt = build_prompt(activity("running"), [], metrics("running"))

    assert "texto crudo" not in prompt
    assert "s3_key" not in prompt
    assert "external_id" not in prompt
    assert "position_lat" not in prompt


def test_missing_perceived_effort_is_explicit() -> None:
    item = activity("running")
    item.coros_detail = None
    prompt = build_prompt(item, [], metrics("running"))

    assert "Esfuerzo percibido: sin dato." in prompt
