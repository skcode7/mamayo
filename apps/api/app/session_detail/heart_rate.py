"""Resumen, zonas y buckets de frecuencia cardíaca."""

from __future__ import annotations

from ..profile.service import compute_hr_zones


def build_heart_rate(series: dict | None, max_hr: int | None) -> dict | None:
    minutes = (series or {}).get("heart_rate_minutes") or []
    if not minutes:
        return None
    total = sum(int(bucket.get("samples") or 0) for bucket in minutes)
    if total <= 0:
        return None
    weighted = sum(
        float(bucket.get("avg") or 0) * int(bucket.get("samples") or 0)
        for bucket in minutes
    )
    minimums = [
        bucket["min"] for bucket in minutes if bucket.get("min") is not None
    ]
    maximums = [
        bucket["max"] for bucket in minutes if bucket.get("max") is not None
    ]
    summary = {
        "samples": total,
        "avg": round(weighted / total, 1),
        "min": min(minimums) if minimums else None,
        "max": max(maximums) if maximums else None,
        "minutes": len(minutes),
        "start": minutes[0].get("at"),
        "end": minutes[-1].get("at"),
    }

    zones = None
    if max_hr:
        definitions = compute_hr_zones(max_hr)
        seconds = {zone["zone"]: 0 for zone in definitions}
        for bucket in minutes:
            average = bucket.get("avg")
            samples = int(bucket.get("samples") or 0)
            if average is None:
                continue
            for zone in definitions:
                if zone["min_bpm"] <= average <= zone["max_bpm"]:
                    seconds[zone["zone"]] += samples
                    break
        zones = [
            {
                **zone,
                "seconds": seconds[zone["zone"]],
                "percent": round(seconds[zone["zone"]] / total * 100, 1),
            }
            for zone in definitions
        ]

    return {"summary": summary, "zones": zones, "buckets": minutes}
