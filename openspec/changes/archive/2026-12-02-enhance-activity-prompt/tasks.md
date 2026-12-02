# Tasks

## 1. Dependencia y modelo

- [x] 1.1 Agregar `fitdecode`, crear `activity_fit_metrics` con `summary`, `laps`, `sets`, `splits`, `structure`, `parser_version` y `status`, y agregar `activities.coros_detail`; verificar `alembic upgrade head` y `downgrade base`.
- [x] 1.2 Implementar el parser de `getActivityDetail` para esfuerzo percibido, carga, TE, foco y performance, y guardar `parsed`, `raw` y `fetched_at`; verificar con el texto real de una actividad.

## 2. Parser FIT

- [x] 2.1 Extraer `session` y `lap` al resumen: distancia, tiempo en movimiento, tiempo total, pausas, ritmo/velocidad, FC media/máx, cadencia, zancada, potencia, desnivel, temperatura y calorías; verificar campos nulos en fuerza y gym cardio.
- [x] 2.2 Guardar todos los laps sin etiquetas de fase y marcar solo bloques explícitos `total_body`; verificar con un FIT de 3 laps y otro con muchos laps que no se asuma un lap principal.
- [x] 2.3 Parsear los mensajes `set` con categoría, subtipo, repeticiones, peso, duración, descanso y FC del lap; verificar peso corporal, subtipo ausente y que las repeticiones de `total_body` no sumen al trabajo.
- [x] 2.4 Calcular splits de 1 km para running y 5 km para ciclismo desde los registros, con máximo 50 filas y sin guardar la serie por segundo; verificar running, ciclismo y deporte sin distancia.
- [x] 2.5 Crear fixtures o frames simulados para running, fuerza, gym cardio y ciclismo; verificar que las pruebas no dependan de FIT personales.

## 3. Sync, detalle y backfill

- [x] 3.1 Implementar el repositorio de `activity_fit_metrics` con upsert por `activity_id`; verificar que reparsear actualiza sin duplicar.
- [x] 3.2 Integrar el parseo del FIT en la sincronización; verificar que un FIT inválido no aborta el sync y deja el error registrado.
- [x] 3.3 Consultar `getActivityDetail` en el sync solo para actividades sin detalle, con máximo 10 por ejecución; verificar que un fallo no aborta el sync y que el aviso queda registrado.
- [x] 3.4 Crear scripts de backfill para métricas FIT y detalle de COROS; verificar que informan procesadas, omitidas y fallidas.
- [x] 3.5 Implementar `GET /activities/{id}/fit-metrics` con resumen, laps, sets y splits; verificar `404` sin métricas y ausencia de registros, GPS y claves S3.

## 4. Prompt por deporte

- [x] 4.1 Agregar el encabezado común con deporte, sesión, fecha local, tiempos, pausas, distancia, ritmo/velocidad, FC, cadencia, zancada, potencia, desnivel, temperatura, RPE, carga y TE; verificar que los campos ausentes se omiten.
- [x] 4.2 Construir el bloque de running con laps completos, splits de 1 km, pausas y detalle de FC, ritmo y desnivel; verificar el formato con la actividad del 29-nov.
- [x] 4.3 Construir el bloque de fuerza con series de trabajo/descanso, repeticiones, volumen externo, ejercicios y bloques inicial/final; verificar el formato con la actividad del 1-dic.
- [x] 4.4 Construir el bloque provisional de ciclismo, el bloque de gym cardio y el bloque genérico; verificar que cada uno omita los datos que no existen.
- [x] 4.5 Aplicar los límites del prompt: máximo 50 laps, 50 splits y 12 ejercicios, sin registros por segundo, GPS, claves S3 ni zonas de FC; verificar el tamaño y que no se inventen datos.
- [x] 4.6 Verificar que el análisis siga usando `activity_analysis` con `reasoning.effort = none` y `max_tokens = 2500`.

## 5. Documentación y verificación final

- [x] 5.1 Crear `docs/fit-metrics.md` y actualizar `docs/ai.md`, README y `apps/api/README.md` con el formato por deporte y el origen del RPE; verificar que coincida con el código.
- [x] 5.2 Agregar tests del parser FIT, parser de detalle, repositorio, prompt por deporte, endpoint, sync y backfill; verificar los casos nulos y los errores.
- [x] 5.3 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 5.4 Ejecutar los backfills locales y revisar análisis reales de running, fuerza y gym cardio; verificar que el prompt use RPE, laps, sets y splits.
- [x] 5.5 Ejecutar `openspec validate enhance-activity-prompt --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Implementar y archivar `enhance-activity-prompt` después de revisar los análisis reales con FIT y detalle de COROS.
- Validar el bloque de ciclismo con una salida real; si cambian los campos, ajustar solo el bloque y sus pruebas.
- Zonas de FC, carga propia y análisis de capturas quedan para cambios posteriores.
