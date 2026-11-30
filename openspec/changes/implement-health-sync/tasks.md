# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear los modelos `HealthDaily` y `HealthTimeseries` con clave única por fecha y por `(date, metric)`; verificar que importen y que las columnas esperadas existan.
- [x] 1.2 Crear la migración de Alembic y verificar `alembic upgrade head` y `alembic downgrade base` contra PostgreSQL.
- [x] 1.3 Implementar el repositorio de salud con upsert por fecha, actualización por campo y consultas paginadas; verificar con tests de días vacíos, actualización parcial y duplicados.

## 2. Parsers de salud

- [x] 2.1 Parsear `queryDailyHealthData` (pasos, calorías, ejercicio, estrés, sueño, HR) con campos opcionales; verificar con fixtures sintéticos.
- [x] 2.2 Parsear `querySleepOverview` y `querySleepHrv` (score, etapas, promedio, baseline, rango, evaluación); verificar con fixtures de noches completas e incompletas.
- [x] 2.3 Parsear `queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel` y `queryRecoveryStatus`; verificar valores diarios y recuperación actual.
- [x] 2.4 Documentar los formatos y límites de cada herramienta; verificar que los fixtures no contengan datos personales reales.

## 3. Sincronización de salud

- [x] 3.1 Implementar el cliente de las herramientas de salud con token Bearer y payload crudo; verificar con un fake los casos de éxito y herramienta ausente.
- [x] 3.2 Dividir rangos mayores a 7 días en ventanas consecutivas y consolidar por fecha; verificar 30 días con un fake.
- [x] 3.3 Implementar `SyncService` para el scope `health` con actualización parcial e idempotencia; verificar doble sincronización sin duplicados.
- [x] 3.4 Manejar fallas parciales, falta de conexión y errores del MCP; verificar `409`, ejecución fallida y conservación de datos de otras herramientas.

## 4. Endpoints

- [x] 4.1 Implementar `POST /integrations/coros/sync/health` con `days` entre 1 y 90; verificar `200`, `409` y `422`.
- [x] 4.2 Implementar `GET /health/daily` con rango, paginación y orden descendente; verificar los datos normalizados.
- [x] 4.3 Implementar `GET /health/hrv` con rango y paginación; verificar que no exponga la serie temporal cruda.
- [x] 4.4 Verificar que las respuestas no incluyan payloads, tokens ni datos identificatorios innecesarios.

## 5. Documentación

- [x] 5.1 Actualizar `README.md` y `apps/api/README.md` con los endpoints de salud y un ejemplo de sincronización; verificar que las rutas coincidan.
- [x] 5.2 Documentar en `docs/` los límites de 7 días, la consolidación y el carácter no médico de los datos.

## 6. Verificación final

- [x] 6.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 6.2 Levantar Docker, aplicar migraciones y verificar `/health`, la sincronización y las consultas de salud.
- [x] 6.3 Ejecutar `openspec validate implement-health-sync --strict` y verificar que el cambio es válido.
- [x] 6.4 Conectar COROS y sincronizar 7 días reales; verificar sueño, HRV, FC y estrés, y repetir para comprobar idempotencia.

## Workflow follow-up

- Archivar el cambio después de revisar la sincronización real.
- El siguiente cambio implementa planes y calendario.
