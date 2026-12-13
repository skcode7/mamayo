# Dashboard

Resumen agregado de solo lectura para la pantalla principal. Consolida actividades,
salud, plan, próximas sesiones y competencias en una sola respuesta. No requiere
conexión con COROS ni modifica datos.

## Endpoint

```http
GET /dashboard/summary?days=28
```

- `days`: entero entre `1` y `90`. Valor predeterminado `28`.
- El periodo incluye el día actual y los `days - 1` días anteriores, en la fecha local
  del perfil.
- Una base sin datos responde `200` con ceros, listas vacías y `null`.

```bash
curl "http://localhost:8000/dashboard/summary?days=28"
```

## Respuesta

```json
{
  "period": { "from": "2026-11-03", "to": "2026-11-30", "days": 28 },
  "weekly_goal": {
    "target_distance_meters": 40000,
    "current_week": {
      "from": "2026-11-30",
      "to": "2026-12-06",
      "distance_meters": 28000
    },
    "previous_week": {
      "from": "2026-11-23",
      "to": "2026-11-29",
      "distance_meters": 19200
    },
    "updated_at": "2026-12-01T12:00:00Z"
  },
  "activities": {
    "count": 5,
    "distance_meters": 19200,
    "duration_seconds": 12187,
    "avg_pace_seconds_per_km": 402,
    "avg_hr": 114,
    "by_sport": [
      {
        "sport_type": 100,
        "sport_name": "Outdoor Run",
        "count": 2,
        "distance_meters": 19200,
        "duration_seconds": 7711
      }
    ],
    "recent": [
      {
        "id": 1,
        "sport_type": 100,
        "sport_name": "Outdoor Run",
        "started_at": "2026-11-29T12:15:32Z",
        "distance_meters": 13500,
        "duration_seconds": 5296,
        "avg_pace_seconds_per_km": 392,
        "avg_hr": 149
      }
    ]
  },
  "health": {
    "latest": {
      "date": "2026-11-30",
      "hrv_avg_ms": null,
      "hrv_status": null,
      "resting_hr": null,
      "sleep_total_minutes": null,
      "sleep_score": null,
      "recovery_pct": 84,
      "recovery_level": "Normal",
      "stress_avg": null
    },
    "averages": {
      "hrv_avg_ms": 59,
      "resting_hr": 57,
      "sleep_total_minutes": 415,
      "recovery_pct": 84,
      "stress_avg": 36
    }
  },
  "training": {
    "active_plan": {
      "id": 1,
      "name": "P10017",
      "status": "In progress",
      "plan_type": "custom",
      "start_date": "2026-11-23",
      "end_date": "2027-01-22",
      "weeks": 8
    },
    "upcoming": [
      {
        "id": 4,
        "date": "2026-12-01",
        "name": "P10575",
        "sport_type": 4,
        "status": "Not started",
        "estimated_seconds": 1528
      }
    ]
  },
  "competitions": {
    "recent": [
      {
        "id": 7,
        "date": "2023-11-25",
        "name": "Glorias SDQ",
        "discipline": "running",
        "distance_meters": 8000,
        "official_time_seconds": 2345,
        "pace_seconds_per_km": 293
      }
    ]
  },
  "generated_at": "2026-11-30T18:01:34Z"
}
```

## Cálculos

- **Actividades del periodo:** cantidad, distancia y duración totales.
- **Ritmo promedio:** `duración / distancia` de las actividades con ambas métricas,
  convertido a segundos por kilómetro. Pondera por distancia, no promedia ritmos.
- **FC promedio:** media de `avg_hr` de las actividades que tienen el dato.
- **Desglose por deporte:** agrupado por código y nombre, ordenado por distancia.
- **Salud:** último registro del periodo y promedios de HRV, FC en reposo, sueño,
  recuperación y estrés. Los nulos no cuentan para el promedio.
- **Plan activo:** el plan con estado `In progress` y fecha de inicio más reciente.
- **Próximas sesiones:** hasta 5 desde hoy, ordenadas por fecha.
- **Actividades recientes:** las 5 últimas por fecha de inicio, aunque estén fuera
  del periodo.
- **Competencias recientes:** las 3 últimas por fecha, aunque estén fuera del
  periodo.
- **Objetivo semanal:** objetivo vigente, distancia de running de la semana actual y
  de la anterior, con semanas lunes–domingo en la fecha local del perfil. Ver
  `docs/goals.md`.

## Límites

- No calcula CTL, ATL, TRIMP ni TSS; esas métricas requieren perfil y zonas de FC.
- No incluye perfil, peso, objetivos ni composición corporal.
- Los promedios de salud son descriptivos, no médicos ni un diagnóstico.
- No expone payloads crudos, claves S3, URLs firmadas ni contenido FIT.
- No hay caché: cada consulta agrega en PostgreSQL.
- El periodo y el objetivo semanal usan la fecha local del perfil.

## Consultas internas

El módulo vive en `apps/api/app/dashboard/` y separa schemas, repositorio, servicio y
router. Las consultas usan agregados de SQLAlchemy; si el volumen crece, el siguiente
paso es indexar `activities.started_at` o añadir una caché.

## Sugerencia de workout

Cuando no hay sesión planificada para el día siguiente, Inicio muestra una tarjeta para
generar una propuesta con el modelo de `workout_generation`. Aprobar crea una sesión
local `origin = "app"` que aparece como próximo workout. Ver
[`docs/workout-suggestion.md`](workout-suggestion.md).
