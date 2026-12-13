"""Prompt para proponer un workout con el contexto real del usuario."""

from __future__ import annotations

import json
from datetime import date

SYSTEM_PROMPT = (
    "Eres un entrenador que propone una sesión de entrenamiento para el día siguiente. "
    "Usa solo los datos del contexto; no inventes métricas, lesiones, ejercicios, pesos "
    "ni diagnósticos. Escribe en español de Ecuador con tú, sin voseo. Responde solo "
    "con un objeto JSON válido, sin Markdown ni texto adicional."
)

CONTRACT = """{
  "sport": "running|trail|cycling|strength|gym_cardio",
  "title": "texto corto",
  "duration_seconds": 1800,
  "intensity": "Z2",
  "summary": "una frase con la sesión propuesta",
  "rationale": "por qué encaja con carga, preferencias y calendario",
  "phases": [
    {
      "kind": "warmup|work|recovery|cooldown|block",
      "target": "10:00 o 5 km",
      "distance_meters": 5000,
      "duration_seconds": 600,
      "intensity": "Z1",
      "notes": "opcional"
    }
  ]
}"""


def build_suggestion_prompt(
    context: dict, target_date: date, profile_notes: str | None = None
) -> str:
    lines = [
        f"Propón una sesión para {target_date.isoformat()}.",
        "No hay sesión planificada ese día. No escribas en COROS.",
        "",
        "## Contexto",
        f"- Hoy: {context.get('as_of')}",
        f"- Zona horaria: {context.get('timezone')}",
    ]
    profile = context.get("profile") or {}
    lines.append(
        f"- FC máxima: {profile.get('max_hr') or 'sin dato'}; "
        f"zonas: {'sí' if profile.get('hr_zones') else 'sin dato'}; "
        f"peso: {profile.get('weight_kg') or 'sin dato'} kg; "
        f"threshold pace: {profile.get('threshold_pace_seconds_per_km') or 'sin dato'} s/km."
    )
    prefs = profile.get("training_preferences") or {}
    lines.append(
        "- Preferencias: "
        f"días {prefs.get('available_weekdays') or 'sin dato'}, "
        f"duración máxima {prefs.get('max_session_minutes') or 'sin dato'} min, "
        f"equipo {prefs.get('equipment') or 'sin dato'}, "
        f"deportes {prefs.get('preferred_sports') or 'sin dato'}."
    )
    if prefs.get("notes"):
        lines.append(f"- Notas no médicas: {prefs['notes']}")
    if profile_notes:
        lines.append(f"- Nota adicional: {profile_notes}")

    for key in ("last_7_days", "last_14_days"):
        window = (context.get("windows") or {}).get(key) or {}
        lines.append(
            f"- {key}: {window.get('activities', 0)} actividades, "
            f"{window.get('running_km', 0)} km running, "
            f"carga {window.get('training_load', {}).get('total', 0)}, "
            f"días consecutivos {window.get('consecutive_days', 0)}; "
            f"faltantes {window.get('missing') or 'ninguno'}."
        )

    upcoming = context.get("upcoming") or {}
    lines.append(
        f"- Próximos días libres: {upcoming.get('free_dates') or 'sin dato'}; "
        f"sesiones siguientes: {json.dumps(upcoming.get('days') or [], ensure_ascii=False)[:800]}"
    )

    lines.extend(
        [
            "",
            "## Reglas",
            "- Elige un deporte de las preferencias o, si no hay, running.",
            "- Respeta la duración máxima; si no existe, usa entre 30 y 60 minutos.",
            "- Incluye calentamiento, trabajo y enfriamiento en running, trail y ciclismo.",
            "- En fuerza usa bloques y duración; no inventes ejercicios, series ni pesos.",
            "- Usa intensidad por zona o rango cuando el perfil lo permita; si falta, descríbela.",
            "- La justificación debe citar carga reciente, preferencias o ausencia de plan.",
            "- Responde solo el JSON con este contrato exacto:",
            CONTRACT,
        ]
    )
    return "\n".join(lines)
