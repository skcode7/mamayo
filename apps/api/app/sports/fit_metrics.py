"""Parser de FIT para métricas agregadas por actividad.

No guarda la serie de registros: solo resumen, laps, sets, splits y bloques
explícitos. La serie se usa únicamente para calcular pausas, deriva de FC y splits.
"""

from __future__ import annotations

import io
import math
import statistics
import warnings
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime

import fitdecode
from fitdecode import profile as fit_profile

PARSER_VERSION = 2
RUNNING = "running"
CYCLING = "cycling"
STRENGTH = "training"


@dataclass(frozen=True)
class ParsedFitMetrics:
    summary: dict
    laps: list[dict]
    sets: list[dict]
    splits: list[dict]
    structure: dict
    series: dict


def parse_fit_bytes(data: bytes) -> ParsedFitMetrics:
    messages: dict[str, list[dict]] = defaultdict(list)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with fitdecode.FitReader(
            io.BytesIO(data), check_crc=fitdecode.CrcCheck.DISABLED
        ) as fit:
            for frame in fit:
                if frame.frame_type != fitdecode.FIT_FRAME_DATA:
                    continue
                messages[frame.name].append(
                    {field.name: field.value for field in frame.fields}
                )

    session = messages.get("session", [{}])[0]
    laps = messages.get("lap", [])
    sets = messages.get("set", [])
    records = messages.get("record", [])
    events = messages.get("event", [])
    sport = session.get("sport")
    sub_sport = session.get("sub_sport")
    is_strength = sub_sport == "strength_training" or sport == STRENGTH

    paused = (0, 0.0, 0.0) if is_strength else _pauses(events)
    summary = _summary(
        session,
        records,
        sport=sport,
        sub_sport=sub_sport,
        pauses=paused,
        sets=sets,
    )
    lap_rows = _laps(laps, sport=sport)
    set_rows = _sets(sets, lap_rows, sport=sport)
    splits = _splits(records, sport=sport)
    structure = _structure(set_rows)
    return ParsedFitMetrics(
        summary=summary,
        laps=lap_rows,
        sets=set_rows,
        splits=splits,
        structure=structure,
        series=_heart_rate_series(records),
    )


def _value(row: dict, *names):
    for name in names:
        value = row.get(name)
        if value is not None and not (
            isinstance(value, float) and math.isnan(value)
        ):
            return value
    return None


def _seconds(value) -> float | None:
    if value is None:
        return None
    try:
        return round(float(value), 1)
    except (TypeError, ValueError):
        return None


def _cadence(row: dict, sport: str | None, *, maximum: bool = False) -> tuple[float | None, str | None]:
    if sport == RUNNING:
        value = _value(
            row,
            "max_running_cadence" if maximum else "avg_running_cadence",
            "max_cadence" if maximum else "avg_cadence",
        )
        if value is None:
            return None, "spm"
        return round(float(value) * 2, 1), "spm"
    if sport == CYCLING:
        value = _value(row, "max_cadence" if maximum else "avg_cadence")
        if value is None:
            return None, "rpm"
        return round(float(value), 1), "rpm"
    value = _value(row, "max_cadence" if maximum else "avg_cadence")
    if value in (None, 0):
        return None, None
    return round(float(value), 1), "rpm"


def _pace(seconds: float | None, distance_meters: float | None) -> float | None:
    if not seconds or not distance_meters:
        return None
    return round(seconds / (distance_meters / 1000), 1)


def _speed_kmh(speed_mps) -> float | None:
    if speed_mps in (None, 0):
        return None
    return round(float(speed_mps) * 3.6, 2)


def _summary(
    session: dict,
    records: list[dict],
    *,
    sport: str | None,
    sub_sport: str | None,
    pauses: tuple[int, float, float],
    sets: list[dict],
) -> dict:
    timer = _seconds(session.get("total_timer_time"))
    elapsed = _seconds(session.get("total_elapsed_time"))
    distance = session.get("total_distance")
    speed = _value(session, "enhanced_avg_speed", "avg_speed")
    max_speed = _value(session, "enhanced_max_speed", "max_speed")
    cadence, cadence_unit = _cadence(session, sport)
    max_cadence, max_cadence_unit = _cadence(session, sport, maximum=True)
    stride = session.get("avg_step_length")
    power = session.get("avg_power")
    summary = {
        "sport": sport,
        "sub_sport": sub_sport,
        "distance_meters": round(float(distance), 1) if distance else None,
        "timer_seconds": timer,
        "elapsed_seconds": elapsed,
        "pace_seconds_per_km": _pace(timer, distance),
        "avg_speed_kmh": _speed_kmh(speed),
        "max_speed_kmh": _speed_kmh(max_speed),
        "avg_hr": session.get("avg_heart_rate"),
        "max_hr": session.get("max_heart_rate"),
        "min_hr": session.get("min_heart_rate"),
        "calories": session.get("total_calories"),
        "temperature_c": session.get("avg_temperature"),
        "ascent_m": session.get("total_ascent"),
        "descent_m": session.get("total_descent"),
        "cadence": cadence,
        "cadence_unit": cadence_unit,
        "max_cadence": max_cadence,
        "max_cadence_unit": max_cadence_unit,
        "stride_length_m": (
            round(float(stride) / 1000, 3) if stride else None
        ),
        "power_w": power if power else None,
        "record_count": len(records),
        "pause_count": pauses[0],
        "pause_seconds": pauses[1],
        "longest_pause_seconds": pauses[2],
        "parser_version": PARSER_VERSION,
    }
    moving = _moving_records(records)
    summary["hr_drift_bpm"] = _hr_drift(moving)
    summary["pace_p10_s_km"] = _pace_percentile(moving, 10)
    summary["pace_p50_s_km"] = _pace_percentile(moving, 50)
    summary["pace_p90_s_km"] = _pace_percentile(moving, 90)

    if sets:
        work = [row for row in _sets(sets, [], sport=sport) if row["block"] == "trabajo"]
        rest = [row for row in _sets(sets, [], sport=sport) if row["set_type"] == "rest"]
        blocks = [row for row in _sets(sets, [], sport=sport) if row["block"] in ("inicio", "fin")]
        work_seconds = round(sum(row["duration_seconds"] or 0 for row in work), 1)
        rest_seconds = round(sum(row["duration_seconds"] or 0 for row in rest), 1)
        block_seconds = round(sum(row["duration_seconds"] or 0 for row in blocks), 1)
        summary.update(
            {
                "work_sets": len(work),
                "rest_sets": len(rest),
                "work_seconds": work_seconds,
                "rest_seconds": rest_seconds,
                "block_seconds": block_seconds,
                "work_rest_ratio": (
                    round(work_seconds / rest_seconds, 2) if rest_seconds else None
                ),
                "total_reps": sum(row["repetitions"] or 0 for row in work),
                "external_volume_kg": round(
                    sum(row["volume_kg"] or 0 for row in work), 1
                ),
                "exercise_count": len(
                    {(row["category"], row["exercise"]) for row in work}
                ),
                "beyond_sets_seconds": (
                    round(elapsed - timer, 1)
                    if elapsed is not None and timer is not None and elapsed > timer
                    else 0.0
                ),
            }
        )
    return summary


def _laps(laps: list[dict], *, sport: str | None) -> list[dict]:
    rows = []
    for lap in laps:
        distance = lap.get("total_distance")
        timer = _seconds(lap.get("total_timer_time"))
        speed = _value(lap, "enhanced_avg_speed", "avg_speed")
        max_speed = _value(lap, "enhanced_max_speed", "max_speed")
        cadence, cadence_unit = _cadence(lap, sport)
        max_cadence, max_cadence_unit = _cadence(lap, sport, maximum=True)
        stride = lap.get("avg_step_length")
        rows.append(
            {
                "message_index": lap.get("message_index"),
                "sport": lap.get("sport"),
                "sub_sport": lap.get("sub_sport"),
                "distance_meters": (
                    round(float(distance), 1) if distance else None
                ),
                "duration_seconds": timer,
                "elapsed_seconds": _seconds(lap.get("total_elapsed_time")),
                "pace_seconds_per_km": _pace(timer, distance),
                "speed_kmh": _speed_kmh(speed),
                "max_speed_kmh": _speed_kmh(max_speed),
                "avg_hr": lap.get("avg_heart_rate"),
                "max_hr": lap.get("max_heart_rate"),
                "ascent_m": lap.get("total_ascent"),
                "descent_m": lap.get("total_descent"),
                "cadence": cadence,
                "cadence_unit": cadence_unit,
                "max_cadence": max_cadence,
                "max_cadence_unit": max_cadence_unit,
                "stride_length_m": (
                    round(float(stride) / 1000, 3) if stride else None
                ),
                "power_w": lap.get("avg_power") or None,
                "calories": lap.get("total_calories"),
                "temperature_c": lap.get("avg_temperature"),
            }
        )
    return rows


def _sets(sets: list[dict], laps: list[dict], *, sport: str | None) -> list[dict]:
    if not sets:
        return []
    lap_by_index = {row.get("message_index"): row for row in laps}
    active_indices = [
        index for index, row in enumerate(sets) if row.get("set_type") == "active"
    ]
    rows = []
    for index, row in enumerate(sets):
        category = row.get("category")
        subtype = row.get("category_subtype")
        duration = _seconds(row.get("duration"))
        repetitions = row.get("repetitions")
        weight = row.get("weight")
        block = None
        if row.get("set_type") == "active":
            if category == "total_body" and index == active_indices[0]:
                block = "inicio"
            elif category == "total_body" and index == active_indices[-1]:
                block = "fin"
            else:
                block = "trabajo"
        rest_after = None
        if (
            row.get("set_type") == "active"
            and index + 1 < len(sets)
            and sets[index + 1].get("set_type") == "rest"
        ):
            rest_after = _seconds(sets[index + 1].get("duration"))
        lap = lap_by_index.get(row.get("message_index"))
        rows.append(
            {
                "message_index": row.get("message_index"),
                "set_type": row.get("set_type"),
                "category": category,
                "category_subtype": subtype,
                "exercise": _exercise_label(category, subtype),
                "duration_seconds": duration,
                "repetitions": repetitions,
                "weight_kg": round(float(weight), 2) if weight is not None else None,
                "volume_kg": (
                    round(float(weight) * repetitions, 1)
                    if weight is not None and repetitions is not None
                    else None
                ),
                "rest_after_seconds": rest_after,
                "avg_hr": lap.get("avg_hr") if lap else None,
                "max_hr": lap.get("max_hr") if lap else None,
                "calories": lap.get("calories") if lap else None,
                "block": block,
            }
        )
    return rows


def _structure(sets: list[dict]) -> dict:
    blocks = [
        {"type": row["block"], "seconds": row["duration_seconds"]}
        for row in sets
        if row.get("block") in ("inicio", "fin")
    ]
    return {"blocks": blocks}


def _exercise_label(category: str | None, subtype: int | None) -> str | None:
    if not category or subtype is None:
        return None
    field_type = fit_profile.FIELD_TYPES.get(f"{category}_exercise_name")
    if field_type is None:
        return None
    return field_type.enum.get(subtype)


def _pauses(events: list[dict]) -> tuple[int, float, float]:
    pauses: list[float] = []
    stopped: datetime | None = None
    for event in events:
        if event.get("event") != "timer":
            continue
        timestamp = event.get("timestamp")
        kind = event.get("event_type")
        if kind in ("stop_all", "stop") and stopped is None:
            stopped = timestamp
        elif kind in ("start", "start_all") and stopped is not None:
            if timestamp is not None and timestamp > stopped:
                pauses.append((timestamp - stopped).total_seconds())
            stopped = None
    return (
        len(pauses),
        round(sum(pauses), 1),
        round(max(pauses), 1) if pauses else 0.0,
    )


def _heart_rate_series(records: list[dict]) -> dict:
    buckets: dict[str, dict] = {}
    for row in records:
        timestamp = row.get("timestamp")
        heart_rate = row.get("heart_rate")
        if not isinstance(timestamp, datetime) or heart_rate is None:
            continue
        moment = timestamp if timestamp.tzinfo else timestamp.replace(tzinfo=UTC)
        minute = moment.astimezone(UTC).replace(second=0, microsecond=0)
        key = minute.isoformat()
        bucket = buckets.get(key)
        if bucket is None:
            bucket = {
                "at": key,
                "samples": 0,
                "total": 0.0,
                "min": heart_rate,
                "max": heart_rate,
            }
            buckets[key] = bucket
        bucket["samples"] += 1
        bucket["total"] += float(heart_rate)
        bucket["min"] = min(bucket["min"], heart_rate)
        bucket["max"] = max(bucket["max"], heart_rate)
    return {
        "heart_rate_minutes": [
            {
                "at": key,
                "samples": bucket["samples"],
                "avg": round(bucket["total"] / bucket["samples"], 1),
                "min": bucket["min"],
                "max": bucket["max"],
            }
            for key, bucket in sorted(buckets.items())
        ]
    }


def _moving_records(records: list[dict]) -> list[dict]:
    return [
        row
        for row in records
        if (_value(row, "enhanced_speed", "speed") or 0) > 0.5
    ]


def _hr_drift(records: list[dict]) -> float | None:
    hrs = [row.get("heart_rate") for row in records if row.get("heart_rate")]
    if len(hrs) < 4:
        return None
    middle = len(hrs) // 2
    return round(statistics.mean(hrs[middle:]) - statistics.mean(hrs[:middle]), 1)


def _pace_percentile(records: list[dict], percentile: float) -> float | None:
    paces = []
    for row in records:
        speed = _value(row, "enhanced_speed", "speed")
        if speed:
            paces.append(1000 / float(speed))
    if not paces:
        return None
    if len(paces) == 1:
        return round(paces[0], 1)
    index = max(0, min(8, int(percentile / 10) - 1))
    return round(statistics.quantiles(paces, n=10)[index], 1)


def _splits(records: list[dict], *, sport: str | None) -> list[dict]:
    if sport not in (RUNNING, CYCLING):
        return []
    usable = [
        row
        for row in records
        if row.get("distance") is not None and row.get("timestamp") is not None
    ]
    if len(usable) < 2:
        return []
    total = float(usable[-1]["distance"])
    if total <= 0:
        return []
    base_km = 1.0 if sport == RUNNING else 5.0
    step_km = max(base_km, math.ceil(total / 1000 / 50))
    step_meters = step_km * 1000
    splits = []
    start = 0
    for index in range(1, len(usable)):
        current = usable[index]
        if float(current["distance"]) - float(usable[start]["distance"]) < step_meters:
            continue
        split = _split_row(usable[start : index + 1], sport=sport, number=len(splits) + 1)
        if split:
            splits.append(split)
        start = index
    if float(usable[-1]["distance"]) - float(usable[start]["distance"]) > 50:
        split = _split_row(usable[start:], sport=sport, number=len(splits) + 1)
        if split:
            splits.append(split)
    return splits[:50]


def _split_row(rows: list[dict], *, sport: str, number: int) -> dict | None:
    if not rows:
        return None
    start = rows[0]
    end = rows[-1]
    distance = float(end["distance"]) - float(start["distance"])
    wall_duration = (end["timestamp"] - start["timestamp"]).total_seconds()
    moving_duration = 0.0
    for previous, current in zip(rows, rows[1:]):
        delta = (current["timestamp"] - previous["timestamp"]).total_seconds()
        if delta <= 0:
            continue
        previous_speed = _value(previous, "enhanced_speed", "speed") or 0
        current_speed = _value(current, "enhanced_speed", "speed") or 0
        if previous_speed > 0.5 and current_speed > 0.5:
            moving_duration += delta
    duration = moving_duration or wall_duration
    if distance <= 0 or duration <= 0:
        return None
    hrs = [row.get("heart_rate") for row in rows if row.get("heart_rate")]
    altitudes = [
        _value(row, "enhanced_altitude", "altitude") for row in rows
    ]
    altitudes = [float(value) for value in altitudes if value is not None]
    ascent = sum(
        max(0.0, altitudes[i] - altitudes[i - 1])
        for i in range(1, len(altitudes))
    )
    descent = sum(
        max(0.0, altitudes[i - 1] - altitudes[i])
        for i in range(1, len(altitudes))
    )
    cadences = [
        row.get("cadence")
        for row in rows
        if row.get("cadence") not in (None, 0)
    ]
    powers = [
        row.get("power") for row in rows if row.get("power") not in (None, 0)
    ]
    cadence = round(statistics.mean(cadences), 1) if cadences else None
    max_cadence = round(max(cadences), 1) if cadences else None
    if sport == RUNNING and cadence is not None:
        cadence = round(cadence * 2, 1)
    if sport == RUNNING and max_cadence is not None:
        max_cadence = round(max_cadence * 2, 1)
    max_speed = max(
        (
            float(speed)
            for row in rows
            if (speed := _value(row, "enhanced_speed", "speed")) is not None
        ),
        default=None,
    )
    pace = round(duration / (distance / 1000), 1)
    return {
        "index": number,
        "distance_meters": round(distance, 1),
        "duration_seconds": round(duration, 1),
        "pace_seconds_per_km": pace,
        "speed_kmh": round((distance / 1000) / (duration / 3600), 2),
        "max_speed_kmh": _speed_kmh(max_speed),
        "avg_hr": round(statistics.mean(hrs), 1) if hrs else None,
        "max_hr": max(hrs) if hrs else None,
        "ascent_m": round(ascent, 1),
        "descent_m": round(descent, 1),
        "cadence": cadence,
        "max_cadence": max_cadence,
        "cadence_unit": "spm" if sport == RUNNING else "rpm",
        "power_w": round(statistics.mean(powers), 1) if powers else None,
    }
