# Tasks

## 1. Serie de FC y reparseo

- [x] 1.1 Crear migración `0021_session_detail_series` con `activity_fit_metrics.series` (JSON nullable) después de `0020_unique_indexes`; verificar upgrade, downgrade y upgrade en base temporal.
- [x] 1.2 Agregar al parser buckets de FC por minuto (`samples`, `avg`, `min`, `max`) y `PARSER_VERSION = 2`; verificar con tests de gym cardio con FC, running con FC y FIT sin FC.
- [x] 1.3 Reparsear en el sync y el backfill cuando `parser_version` sea anterior; verificar con tests de métricas `parsed` viejas y con un FIT ilegible que no se pierde la actividad.
- [x] 1.4 Documentar la serie de FC, el límite de no guardar segundos y el reparseo en `docs/fit-metrics.md`; verificar que los enlaces relativos resuelven.

## 2. Workouts sueltos y correspondencia

- [x] 2.1 Extender `ScheduleRecord` con `sport_type` y `structure`, y agregar un extractor de `Course JSON` que cuente llaves; verificar con tests de JSON de una línea, multilínea y ausente.
- [x] 2.2 Consultar `queryScheduledWorkoutDetails` para las sesiones sueltas del rango en el data source de planes y conservar el payload crudo; verificar con tests de éxito, deporte fuera del alcance, respuesta sin JSON y error MCP.
- [x] 2.3 Guardar `sport_type` y `structure` en `scheduled_workouts` sin borrar una estructura previa cuando la respuesta no la trae; verificar con tests de upsert y re-sincronización.
- [x] 2.4 Crear el servicio de correspondencia actividad↔workout por fecha local y deporte; verificar con tests de un candidato, varios compatibles, deporte distinto y sin plan.
- [x] 2.5 Documentar la importación de workouts sueltos y la correspondencia en `docs/plans.md`; verificar que el texto aclara que no se etiquetan fases por posición.

## 3. Detalle de sesión y retroalimentación

- [x] 3.1 Crear el constructor de segmentos con fases planas, grupos de intervalos y laps medidos, incluido el emparejamiento por tolerancia y los laps sobrantes; verificar con tests de running con fases, sin plan, fuerza y grupo de intervalos.
- [x] 3.2 Exponer `GET /activities/{id}/session-detail` con `source`, segmentos y FC; verificar con tests de fuerza, running planificado, running sin plan, gym cardio, sin métricas y `404`.
- [x] 3.3 Calcular la distribución por zonas con la FC máxima del perfil y dejarla nula sin ese dato; verificar con tests con y sin `max_hr`.
- [x] 3.4 Ampliar la validación de `PUT /activities/{id}/exercise-feedback/{key}` para claves `phase:<n>` y `lap:<n>`; verificar guardar, reemplazar, `404`, texto vacío y límite de 2000 caracteres.
- [x] 3.5 Documentar el endpoint, las claves de segmento y el formato de la FC en `docs/session-detail.md` y `docs/activity-notes.md`; verificar que los enlaces resuelven.

## 4. Prompt y pantalla de análisis

- [x] 4.1 Incluir fases planificadas, laps medidos, FC de gym cardio y retroalimentación por segmento en el prompt; verificar con tests de prompt de running con plan, sin plan y gym cardio.
- [x] 4.2 Regenerar el schema web y agregar `fetchSessionDetail` tipado; verificar con `pnpm check`.
- [x] 4.3 Reemplazar la tabla fija de ejercicios por una sección adaptativa en el diálogo de `/activities` (fuerza, fases, laps, FC y notas por segmento); verificar 360 px y escritorio con Playwright, sin desbordes y con foco por teclado.
- [x] 4.4 Documentar la pantalla y el prompt en `docs/web.md` y `docs/ai.md`; verificar que ambos describen gym cardio sin distancia ni ritmo inventados.

## 5. Verificación final

- [x] 5.1 Ejecutar el reparseo/backfill en la base local y verificar que la sesión de gym cardio del 30-nov devuelve `heart_rate` con buckets y que la actividad de running conserva sus laps.
- [x] 5.2 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa.
- [x] 5.3 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [x] 5.4 Ejecutar `openspec validate add-session-detail-segments --strict`; verificar que queda listo para archivar.

## Workflow follow-up

- Confirmar con una llamada de sonda el formato exacto de `queryScheduledWorkoutDetails` antes de ajustar el parser en producción.
- Archivar después de completar la verificación y actualizar `CHANGELOG.md` con `pnpm changelog:build`.
