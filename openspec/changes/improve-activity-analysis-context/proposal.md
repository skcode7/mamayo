# Proposal

## Why

El análisis ya recibe métricas FIT, laps, sets y splits, pero la respuesta sigue
siendo genérica en comparación con un análisis conversacional que conoce la intención,
la semana y el plan. En la sesión del 26-nov el prompt tenía los 4x20, las
recuperaciones y la subida, pero el modelo no los convirtió en una lectura útil. En la
tirada del 29-nov, sin notas, faltó contexto para explicar la deriva y la fatiga.

## What Changes

- Pasar el prompt a secciones y tablas Markdown con información claramente
  identificada. No usar JSON ni TOON.
- Agregar métricas derivadas que ya existen o se pueden calcular: ritmo ajustado,
  mejor kilómetro, cadencia máxima, velocidad máxima y subida principal.
- Construir un bloque de **Calidad** con intervalos y recuperaciones caminando cuando
  las notas y los laps lo permitan; si no, listar los laps sin inventar.
- Poner la intención declarada en las notas al inicio del prompt.
- Agregar contexto histórico de la semana de la actividad: objetivo de running,
  progreso, semana anterior, historial reciente y próxima sesión después de la
  actividad.
- Agregar contexto actual para la recomendación: objetivo de la semana actual,
  historial reciente y próxima sesión desde hoy.
- Distinguir explícitamente “lectura histórica” y “recomendación actual”.
- Cambiar la respuesta de 4 a 6 frases por tres secciones breves:
  lectura de la sesión, qué cuidar y para la próxima.
- No inventar sesiones, ejercicios ni datos. Si el plan solo trae un código o no hay
  objetivo, decirlo.
- Mantener el modelo `activity_analysis` sin razonamiento y sin cambios de migración.

## Capabilities

### New Capabilities

- `activity-analysis-context`: contexto histórico y actual para el análisis (objetivo
  semanal, historial reciente y próxima sesión), con separación entre lectura y
  recomendación.

### Modified Capabilities

- `activity-fit-metrics`: agrega métricas derivadas, bloque de calidad, formato
  Markdown y el nuevo contrato de respuesta de tres secciones.

## Impact

- `apps/api/app/analysis/prompt.py`: formato Markdown, secciones, tablas y
  bloques de calidad/contexto.
- `apps/api/app/analysis/service.py`: carga de contexto antes de construir el prompt.
- Consultas de lectura a `weekly_running_goal`, `activities` y `scheduled_workouts`.
- `apps/api/app/sports/fit_metrics.py`: campos derivados que falten (cadencia máxima,
  velocidad máxima, mejor km si aplica).
- `docs/fit-metrics.md` y `docs/ai.md`: formato y contexto.
- Tests del prompt con notas, intervalos, objetivo semanal, próxima sesión y datos
  faltantes.
- Sin cambios en la API pública, la base de datos, dependencias ni UI.
