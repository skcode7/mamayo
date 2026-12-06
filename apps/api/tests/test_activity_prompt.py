from __future__ import annotations

from datetime import UTC, date, datetime

from app.analysis.prompt import build_prompt, sport_kind
from app.models import Activity, ActivityFitMetrics, ScheduledWorkout
from app.session_detail.heart_rate import build_heart_rate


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
                "adjusted_pace_seconds_per_km": 290,
                "best_kilometer_seconds_per_km": 280,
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
        "max_cadence": 180.0 if name == "running" else 95.0 if name == "cycling" else None,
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
            "max_speed_kmh": 35.0,
            "avg_hr": 130,
            "max_hr": 150,
            "ascent_m": 5,
            "descent_m": 2,
            "cadence": 166.0,
            "max_cadence": 180.0,
            "cadence_unit": "spm",
            "power_w": 190,
        },
        {
            "message_index": 1,
            "distance_meters": 1000.0,
            "duration_seconds": 300.0,
            "pace_seconds_per_km": 300.0,
            "speed_kmh": 30.0,
            "max_speed_kmh": 35.0,
            "avg_hr": 150,
            "max_hr": 160,
            "ascent_m": 5,
            "descent_m": 3,
            "cadence": 166.0,
            "max_cadence": 180.0,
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
            "max_speed_kmh": 35.0,
            "avg_hr": 140,
            "max_hr": 150,
            "ascent_m": 5,
            "descent_m": 2,
            "cadence": 166.0,
            "max_cadence": 180.0,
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


def test_running_prompt_is_markdown_with_tables() -> None:
    prompt = build_prompt(activity("running"), ["Nota de prueba"], metrics("running"))

    assert prompt.startswith("## Contexto de la sesión")
    assert "## Resumen" in prompt
    assert "| Distancia | 2,00 km |" in prompt
    assert "| Ritmo | 5:00 /km; ajustado 4:50 /km |" in prompt
    assert "| Mejor km | 4:40 /km |" in prompt
    assert "| Cadencia | media 166 spm / máx 180 spm |" in prompt
    assert "## Laps" in prompt
    assert "| 1 | 1,00 km | 5:00 | 5:00 /km | 130/150 | 166/180 spm | 190 W | +5/-2 |" in prompt
    assert "## Splits" in prompt
    assert "## Respuesta" in prompt
    assert "{" not in prompt


def test_strength_prompt_has_exercise_table_and_context() -> None:
    prompt = build_prompt(activity("strength"), [], metrics("strength"))

    assert "## Ejercicios" in prompt
    assert "| Peso muerto (barbell_deadlift) | 1 | 10 | 10 kg | 100 kg·rep | 30 s | 95/110 |" in prompt
    assert "| Sentadilla (squat) | 1 | 8 | 20 kg | 160 kg·rep | — | 100/120 |" in prompt
    assert "| Series | 2 de trabajo; 1 de descanso |" in prompt
    assert "| Bloques | 2:00 al inicio y 1:40 al final |" in prompt
    assert "## Contexto histórico" in prompt
    assert "Sin contexto histórico disponible." in prompt


def test_cycling_prompt_uses_speed_and_tables() -> None:
    prompt = build_prompt(activity("cycling"), [], metrics("cycling"))

    assert "| Velocidad | media 30,0 km/h; máxima 35,0 km/h |" in prompt
    assert "## Laps" in prompt
    assert "## Splits" in prompt
    assert "| 1 | 1,00 km | 5:00 | 30,0 km/h |" in prompt


def test_gym_prompt_omits_missing_metrics() -> None:
    prompt = build_prompt(activity("gym"), [], metrics("gym"))

    assert "Sin distancia, ritmo, cadencia ni potencia registrados." in prompt
    assert "| Distancia |" not in prompt
    assert "| Ritmo |" not in prompt
    assert "| Cadencia |" not in prompt


def test_generic_prompt_uses_generic_note() -> None:
    prompt = build_prompt(activity("generic"), [], metrics("generic"))

    assert "No hay un bloque específico para este deporte." in prompt


def test_prompt_without_metrics_stays_basic() -> None:
    prompt = build_prompt(activity("running"), [], None)

    assert "Métricas FIT: no disponibles." in prompt
    assert "## Laps" not in prompt
    assert "## Splits" not in prompt
    assert "No des diagnóstico médico" in prompt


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

    assert "| Esfuerzo percibido | sin dato. |" in prompt


def test_notes_come_first() -> None:
    prompt = build_prompt(activity("running"), ["FC 135-145 y 4x20"], metrics("running"))

    assert prompt.index("## Contexto de la sesión") < prompt.index("## Resumen")
    assert "  - FC 135-145 y 4x20" in prompt


def test_quality_block_detects_intervals_and_walking() -> None:
    running = metrics("running")
    running.laps = [
        {
            "message_index": 0,
            "distance_meters": 5000.0,
            "duration_seconds": 2100.0,
            "pace_seconds_per_km": 420.0,
            "avg_hr": 141,
            "max_hr": 155,
            "cadence": 158.0,
            "max_cadence": 180.0,
            "cadence_unit": "spm",
            "power_w": 197,
        },
        {
            "message_index": 1,
            "distance_meters": 90.0,
            "duration_seconds": 20.0,
            "pace_seconds_per_km": 217.0,
            "avg_hr": 138,
            "max_hr": 149,
            "cadence": 200.0,
            "max_cadence": 212.0,
            "cadence_unit": "spm",
            "power_w": 277,
            "max_speed_kmh": 19.9,
        },
        {
            "message_index": 2,
            "distance_meters": 85.0,
            "duration_seconds": 60.0,
            "pace_seconds_per_km": 703.0,
            "avg_hr": 141,
            "max_hr": 146,
            "cadence": 114.0,
            "cadence_unit": "spm",
            "power_w": 172,
        },
        {
            "message_index": 3,
            "distance_meters": 90.0,
            "duration_seconds": 20.0,
            "pace_seconds_per_km": 235.0,
            "avg_hr": 142,
            "max_hr": 147,
            "cadence": 176.0,
            "max_cadence": 190.0,
            "cadence_unit": "spm",
            "power_w": 248,
        },
        {
            "message_index": 4,
            "distance_meters": 90.0,
            "duration_seconds": 60.0,
            "pace_seconds_per_km": 645.0,
            "avg_hr": 149,
            "max_hr": 156,
            "cadence": 122.0,
            "cadence_unit": "spm",
            "power_w": 160,
        },
    ]
    prompt = build_prompt(
        activity("running"), ["Remate con 4x20"], running
    )

    assert "## Calidad" in prompt
    assert "| 1 | 0,09 km | 20 s | 3:37 /km | 138/149 | 200/212 spm | 277 W | 19,9 km/h |" in prompt
    assert "Recuperaciones caminando:" in prompt
    assert "sin intención declarada" not in prompt


def test_quality_block_not_invented_without_notes() -> None:
    running = metrics("running")
    prompt = build_prompt(activity("running"), [], running)

    assert "## Calidad" not in prompt


def test_context_blocks_include_goal_next_workout_and_note() -> None:
    context = {
        "historical": {
            "week_start": "2026-11-23",
            "week_end": "2026-11-29",
            "goal": {
                "target_meters": 15000,
                "current_km": 5.7,
                "percent": 38,
                "previous_km": 0.0,
                "as_of": "2026-11-26",
            },
            "history": {
                "runs": 2,
                "run_km": 19.2,
                "strength": 2,
                "gym": 1,
                "last_quality": {
                    "date": "2026-11-26",
                    "sport_name": "Outdoor Run",
                    "note": "Remate con 4x20",
                },
            },
            "next_workout": {
                "date": "2026-11-27",
                "name": "P10574",
                "is_code": True,
                "sport": "Fuerza",
                "estimated_seconds": 2884,
            },
        },
        "current": {
            "week_start": "2026-11-30",
            "week_end": "2026-12-06",
            "goal": {
                "target_meters": 15000,
                "current_km": 0.0,
                "percent": 0,
                "previous_km": 19.2,
                "as_of": "2026-12-02",
            },
            "history": {"runs": 0, "strength": 3, "gym": 1},
            "next_workout": {
                "date": "2026-12-02",
                "name": "P11873",
                "is_code": True,
                "sport": "Fuerza",
                "estimated_seconds": 2802,
            },
        },
    }
    prompt = build_prompt(activity("running"), [], metrics("running"), context)

    assert "## Contexto histórico (semana de la actividad)" in prompt
    assert "Objetivo: 15 km; acumulado al 2026-11-26: 5,7 km (38%)." in prompt
    assert "Historial (14 días): 2 runs (19,2 km), 2 fuerza, 1 gym cardio." in prompt
    assert "Última calidad: 2026-11-26" in prompt
    assert "Próxima sesión tras la actividad: 2026-11-27 · Fuerza · 48 min · P10574 (sin detalle de ejercicios)." in prompt
    assert "## Contexto actual (para la recomendación)" in prompt
    assert "Objetivo: 15 km; acumulado al 2026-12-02: 0 km (0%)." in prompt
    assert "Próxima sesión desde hoy: 2026-12-02 · Fuerza · 47 min · P11873 (sin detalle de ejercicios)." in prompt


def test_context_blocks_handle_missing_data() -> None:
    prompt = build_prompt(activity("running"), [], metrics("running"), {})

    assert "Sin contexto histórico disponible." in prompt
    assert "Sin contexto actual disponible." in prompt


def test_prompt_includes_planned_phases_and_feedback() -> None:
    workout = ScheduledWorkout(
        external_key="standalone:7",
        date=date(2026, 12, 1),
        name="Trote suave",
        sport_type=1,
        structure={
            "sections": [
                {"sectionType": 1, "targetType": 2, "targetValue": 300},
                {"sectionType": 2, "targetType": 1, "targetValue": 1000},
            ]
        },
    )

    prompt = build_prompt(
        activity("running"),
        [],
        metrics("running"),
        planned_workout=workout,
        exercise_feedback={"phase:1": "Buen tramo."},
    )

    assert "## Fases del workout planificado" in prompt
    assert "Calentamiento · 5:00" in prompt
    assert "1,00 km" in prompt
    assert "Buen tramo." in prompt
    assert "no etiquetes laps por su posición" in prompt


def test_sport_kind_recognizes_gravel_bike_by_name() -> None:
    row = Activity(
        external_id="gravel-1",
        sport_type=203,
        sport_name="Gravel Bike",
    )

    assert sport_kind(row, {}) == "cycling"


def test_prompt_without_plan_keeps_laps_unlabelled() -> None:
    prompt = build_prompt(activity("running"), [], metrics("running"))

    assert "## Fases del workout planificado" not in prompt
    assert "## Laps" in prompt
    assert "Calentamiento" not in prompt


def test_prompt_includes_gym_cardio_heart_rate() -> None:
    row = activity("gym")
    metric = metrics("gym")
    series = {
        "heart_rate_minutes": [
            {"at": "2026-12-01T10:00:00+00:00", "samples": 60, "avg": 130.0, "min": 120, "max": 140},
            {"at": "2026-12-01T10:01:00+00:00", "samples": 60, "avg": 160.0, "min": 150, "max": 170},
        ]
    }
    metric.series = series

    prompt = build_prompt(
        row,
        [],
        metric,
        heart_rate=build_heart_rate(series, 200),
    )

    assert "## Frecuencia cardíaca" in prompt
    assert "FC media 145 ppm" in prompt
    assert "## Zona" in prompt or "Zona" in prompt
    assert "FC media" in prompt
