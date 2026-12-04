# Proposal

## Why

La pantalla de análisis ya genera texto con IA, pero no recibe lo que sabes de la sesión
que no aparece en el FIT: molestias, cómo te sentiste, qué ejercicios costaron. Hoy esa
información se pasa a mano en un chat. Además, el detalle de series y repeticiones
existe en la base, pero no se muestra en la pantalla donde se decide la siguiente
sesión. Este cambio cierra esa brecha y guarda la retroalimentación de forma estructurada,
para que el historial de fuerza y la futura biblioteca de workouts tengan datos propios.

## What Changes

- Las notas de actividad tienen un tipo: **intención**, **indicación** o
  **retroalimentación**. Las notas existentes quedan como intención.
- La pantalla de análisis incluye un campo de **indicación adicional** que se envía al
  prompt y se guarda como nota de tipo indicación.
- El prompt separa intención, indicación, retroalimentación de la sesión y
  retroalimentación por ejercicio.
- La pantalla de análisis muestra la tabla de detalle de ejercicios: ejercicio, series,
  repeticiones, peso, tiempo, descanso y FC.
- Cada ejercicio de la tabla acepta una **retroalimentación por ejercicio** guardada por
  actividad. Se identifica por categoría y subtipo del FIT.
- **BREAKING:** la nota sin tipo se interpreta como intención. Los clientes que creen
  notas deben enviar el tipo cuando no sea intención.

## Capabilities

### New Capabilities

- `activity-exercise-feedback`: retroalimentación por ejercicio de una actividad de
  fuerza, identificada por categoría y subtipo, con lectura y escritura por API.

### Modified Capabilities

- `activity-notes`: tipo de nota y compatibilidad con las notas existentes.
- `activity-analysis`: indicación adicional en la generación y prompt con las secciones
  de retroalimentación.
- `web-activities`: pantalla de análisis con indicación, retroalimentación de sesión y
  tabla de ejercicios con retroalimentación por ejercicio.

## Impact

- Migración `0018_analysis_inputs`: columna `kind` en `activity_notes` y tabla
  `activity_exercise_feedback`.
- `apps/api/app/activity_notes/`, `apps/api/app/analysis/` (service, prompt) y nuevo
  módulo de retroalimentación por ejercicio.
- `apps/web/src/routes/activities/+page.svelte` y cliente tipado.
- Tests de notas, prompt, retroalimentación por ejercicio y contrato de la API.
- Documentación en `docs/activity-notes.md`, `docs/ai.md` y `docs/web.md`.
- Sin cambios en sync, FIT, perfil ni planes de COROS. No escribe en COROS.
