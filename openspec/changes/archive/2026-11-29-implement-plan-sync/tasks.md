# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear los modelos `TrainingPlan` y `ScheduledWorkout` con `external_key` único para sesiones; verificar que importen y que las columnas esperadas existan.
- [x] 1.2 Crear la migración de Alembic y verificar `alembic upgrade head` y `alembic downgrade base` contra PostgreSQL.
- [x] 1.3 Implementar el repositorio de planes y sesiones con upsert, actualización de fecha por clave estable y consultas paginadas; verificar con tests de reprogramación y duplicados.

## 2. Parsers de planes

- [x] 2.1 Parsear `queryTrainingPlanLibrary` (id, nombre, estado, origen, semanas, fechas) con campos opcionales; verificar con fixtures sintéticos.
- [x] 2.2 Parsear `queryTrainingSchedule` (fecha, idInPlan, plan, nombre, deporte, estado, duración/distancia/carga); verificar sesiones de plan e independientes.
- [x] 2.3 Parsear el resumen de `queryTrainingPlanDetails` (fases y cantidad de sesiones) sin perder el payload crudo; verificar con un plan completo y uno incompleto.

## 3. Sincronización de planes

- [x] 3.1 Implementar el cliente de las herramientas de planes con token Bearer y payload crudo; verificar con un fake los casos de éxito y herramienta ausente.
- [x] 3.2 Implementar `SyncService` para el scope `plans` con biblioteca, calendario y detalle de activos; verificar los conteos y el resumen.
- [x] 3.3 Consultar el detalle en ventanas de 28 días y consolidar sesiones; verificar un plan largo con un fake.
- [x] 3.4 Manejar fallas parciales, falta de conexión y errores del MCP; verificar `409`, ejecución fallida y conservación de planes ya importados.

## 4. Endpoints

- [x] 4.1 Implementar `POST /integrations/coros/sync/plans` con rango de fechas; verificar `200`, `409` y `422`.
- [x] 4.2 Implementar `GET /training-plans` con estado y paginación; verificar orden y resumen.
- [x] 4.3 Implementar `GET /training-schedule` con rango y deporte; verificar que no exponga payloads ni IDs internos innecesarios.

## 5. Documentación

- [x] 5.1 Actualizar `README.md` y `apps/api/README.md` con los endpoints de planes y un ejemplo; verificar que las rutas coincidan.
- [x] 5.2 Documentar que la sincronización es solo lectura y que los cambios se hacen en la app de COROS.

## 6. Verificación final

- [x] 6.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 6.2 Levantar Docker, aplicar migraciones y verificar la sincronización y las consultas de planes.
- [x] 6.3 Ejecutar `openspec validate implement-plan-sync --strict` y verificar que el cambio es válido.
- [x] 6.4 Conectar COROS y sincronizar el calendario real; verificar planes, sesiones y que una segunda sincronización no duplique.

## Workflow follow-up

- Archivar el cambio después de revisar la sincronización real.
- El siguiente cambio puede implementar el dashboard o la evaluación de cumplimiento.
