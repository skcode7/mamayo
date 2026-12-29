# Tasks

## 1. Formatos vigentes

- [x] 1.1 Obtener respuestas reales sin secretos de `queryDailyHealthData`, `queryEvoLab` (`recovery` y `overview`) y `queryActivitySummary`; registrar en fixtures anónimos los bloques que necesitan los parsers y verificar que los nombres de campos sean los esperados. La respuesta diaria actual usa `Test RHR` para la frecuencia cardíaca en reposo.

## 2. Salud

- [x] 2.1 Reemplazar en `apps/api/app/health/coros.py` las llamadas a `queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel` y `queryRecoveryStatus` por `queryDailyHealthData` para los indicadores diarios y `queryEvoLab` con `section: "recovery"` para recuperación; verificar argumentos exactos y que el payload crudo use los nombres nuevos en `test_health_data_source.py`.
- [x] 2.2 Extender `apps/api/app/health/parser.py` para extraer FC promedio/mínima/máxima, FC en reposo, estrés y recuperación de los formatos vigentes sin borrar campos ausentes; verificar con fixtures reales en `test_health_parser.py` y `test_health_data_source.py`.
- [x] 2.3 Verificar degradación parcial cuando `queryDailyHealthData` o `queryEvoLab` fallan y que las ventanas de 7 días siguen aplicándose a sueño, HRV y series; agregar pruebas en `test_health_data_source.py` y actualizar `docs/health.md`.

## 3. Actividades

- [x] 3.1 Cambiar `CorosMCPDataSource.fetch_activity_detail` para invocar `queryActivitySummary` con `labelId` y `sportType` (y `queryActivityDetail` solo si la respuesta real exige algún campo ausente); verificar en `test_coros_data_source.py` que no se llama `getActivityDetail`.
- [x] 3.2 Ajustar `parse_activity_detail` y `detail_payload` al texto vigente conservando las claves normalizadas y los campos ausentes en `null`; verificar con fixtures reales en `test_activity_detail.py`.
- [x] 3.3 Verificar que el sync guarda `coros_detail`, un fallo no aborta la sincronización y el backfill `scripts/fetch_activity_details.py` funciona; actualizar docstrings, `docs/fit-metrics.md`, `docs/ai.md`, `docs/coros-mcp-validation.md` y `apps/api/README.md`.

## 4. Perfil

- [x] 4.1 Cambiar `fetch_fitness_assessment` en `apps/api/app/sports/coros.py` para invocar `queryEvoLab` con `section: "overview"`; verificar argumentos y respuesta en pruebas.
- [x] 4.2 Ajustar `parse_fitness_assessment` si cambian las etiquetas del texto nuevo y verificar VO2max, running level, threshold pace, predicciones y campos ausentes en `test_profile.py`; actualizar `docs/profile.md`.

## 5. Verificación final

- [x] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 5.2 Buscar en el código y documentación vigentes referencias invocables a `getActivityDetail`, `queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel`, `queryRecoveryStatus` y `queryFitnessAssessmentOverview`; verificar que solo quedan en documentación histórica o pruebas de regresión.
- [x] 5.3 Ejecutar `openspec validate migrate-coros-mcp-tools --strict` y verificar que el change queda listo.

## Workflow follow-up

- Desplegar la API actualizada y ejecutar una sincronización manual real para verificar que desaparecen los avisos.
- Ejecutar `scripts/fetch_activity_details.py --limit 10` en producción para completar los detalles pendientes.
- Agregar la entrada en `CHANGELOG.md`, regenerar el JSON del changelog y archivar el change.
