# Proposal

## Why

La pantalla de análisis solo detalla sesiones de fuerza. En running, trail y ciclismo
los laps medidos existen pero no se muestran ni se pueden comentar, y las fases del
workout planificado (calentamiento, 7k, 3k, enfriamiento) se pierden porque el sync no
importa el detalle de los workouts sueltos. En gym cardio solo queda el resumen, aunque
el FIT guarda la frecuencia cardíaca segundo a segundo y hoy se descarta. Sin ese
detalle, el análisis y las notas dependen de datos incompletos.

## What Changes

- Importar el `Course JSON` de los workouts sueltos del calendario
  (`queryScheduledWorkoutDetails`) para running, trail y ciclismo, y guardarlo en
  `scheduled_workouts.structure` junto con el deporte.
- Agregar un detalle de sesión que combine, según el deporte:
  - **Fuerza:** los ejercicios y series actuales.
  - **Running, trail y ciclismo:** las fases planificadas del workout cuando exista una
    sesión compatible, con sus objetivos e intensidad; si no, los laps medidos del FIT.
    Cuando haya fases y laps, adjuntar las métricas medidas a la fase que corresponda.
  - **Gym cardio:** resumen y distribución de FC por minuto y por zonas, sin inventar
    distancia, ritmo ni ejercicios.
- Permitir retroalimentación por segmento (ejercicio, fase o lap) reutilizando la tabla
  y el endpoint actuales, con claves estables (`categoría:subtipo`, `phase:<n>`,
  `lap:<n>`).
- Mostrar el detalle en el diálogo de análisis de `/activities` con tabla en escritorio
  y tarjetas en móvil, y permitir escribir notas por segmento.
- Incluir las fases planificadas, los laps medidos y la FC detallada de gym cardio en el
  prompt del análisis con IA.
- Extraer la serie de FC por minuto del FIT y reparsear las actividades cuando la
  versión del parser sea anterior.
- No etiquetar fases por la posición del lap: las etiquetas salen de la estructura
  planificada. Sin estructura, los laps se muestran como laps medidos.

## Capabilities

### New Capabilities

- `activity-session-detail`: detalle unificado de la sesión (ejercicios, fases
  planificadas, laps medidos y FC de gym cardio) con retroalimentación por segmento.

### Modified Capabilities

- `training-plans`: importar y conservar el detalle de los workouts sueltos del
  calendario para running, trail y ciclismo.
- `activity-fit-metrics`: guardar la serie de FC por minuto y reparsear por versión.
- `activity-exercise-feedback`: aceptar claves de segmento además de ejercicios.
- `activity-analysis`: incluir fases planificadas, laps y FC detallada en el prompt.
- `web-activities`: mostrar el detalle de sesión y las notas por segmento.

## Impact

- `activity_fit_metrics` (nueva columna `series`), `scheduled_workouts` (estructura de
  workouts sueltos) y una migración nueva.
- `apps/api/app/sports/fit_metrics.py`, `app/sports/sync.py`, `app/plans/`,
  `app/analysis/prompt.py` y un módulo nuevo de detalle de sesión.
- Endpoint nuevo de detalle y validación ampliada de retroalimentación.
- `apps/web/src/routes/activities/` y cliente tipado regenerado.
- Tests de parser, sync de planes, detalle, retroalimentación, prompt y web.
- Documentación de planes, FIT, análisis y web.
- Sin escrituras en COROS, sin nuevas dependencias y sin gráficos que inventen datos.
