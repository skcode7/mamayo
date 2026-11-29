# Tasks

## 1. Modelo y migración

- [ ] 1.1 Crear los modelos `Activity`, `CorosRawPayload` y `SyncRun` con la restricción única `(external_id, sport_type)`; verificar que importen y que las columnas esperadas existan.
- [ ] 1.2 Crear la migración de Alembic para las tres tablas; verificar `alembic upgrade head` y `alembic downgrade base` contra PostgreSQL en Docker.
- [ ] 1.3 Implementar el repositorio de actividades con upsert, listado paginado y filtros por fecha y deporte; verificar con tests de creación, actualización y deduplicación.

## 2. Parser de actividades

- [ ] 2.1 Implementar conversión de duración (`H:MM:SS`), distancia (`km`), ritmo (`/km`), fechas y timestamps Unix a unidades canónicas; verificar con tests unitarios.
- [ ] 2.2 Implementar el parser de bloques de `querySportRecords` con campos opcionales para running, fuerza y disciplinas sin distancia; verificar con fixtures sintéticos.
- [ ] 2.3 Manejar bloques malformados sin abortar el resto y contar los omitidos; verificar con un fixture con un bloque inválido.
- [ ] 2.4 Documentar el formato esperado y sus limitaciones en el módulo del parser; verificar que los fixtures no contengan datos personales reales.

## 3. Fuente de datos COROS

- [ ] 3.1 Definir el protocolo `SportsDataSource` y el registro `ActivityRecord`; verificar que el parser y el adaptador COROS lo implementen.
- [ ] 3.2 Implementar `CorosMCPDataSource` con el SDK `mcp<2`, token Bearer y `querySportRecords`; verificar con un tool caller falso los casos de éxito y error.
- [ ] 3.3 Reintentar una vez si el MCP responde `401` después de renovar el token; verificar con un fake que el segundo intento usa el token nuevo.
- [ ] 3.4 Conservar el resultado crudo de la herramienta y asociarlo a la sincronización; verificar que el payload guardado sea el JSON completo.

## 4. Servicio de sincronización

- [ ] 4.1 Implementar `SyncService` para orquestar token, consulta, parseo, payload crudo, upsert y cierre de la ejecución; verificar con un data source falso.
- [ ] 4.2 Registrar `SyncRun` con estado, días, encontrados, creados, actualizados, omitidos y error; verificar los conteos en una sincronización exitosa.
- [ ] 4.3 Garantizar idempotencia: dos sincronizaciones del mismo rango no duplican actividades y actualizan campos cambiados; verificar con un test de doble ejecución.
- [ ] 4.4 Manejar ausencia de conexión, error del MCP y fallo de parseo; verificar los códigos de error y que la ejecución quede fallida sin filtrar tokens.

## 5. Endpoints

- [ ] 5.1 Implementar `POST /integrations/coros/sync` con `days` entre 1 y 90 y respuesta de resumen; verificar `200`, `409` sin conexión, `422` rango inválido y `502` error del MCP.
- [ ] 5.2 Implementar `GET /activities` con `limit`, `offset`, `from`, `to` y `sport_type`; verificar paginación, orden descendente y total.
- [ ] 5.3 Verificar que ni el listado ni la sincronización expongan payloads crudos, tokens o secretos.

## 6. Documentación

- [ ] 6.1 Actualizar `README.md` con los endpoints de sincronización y consulta, y un ejemplo de uso; verificar que los comandos y rutas coincidan con la API.
- [ ] 6.2 Actualizar `apps/api/README.md` con el flujo de sincronización y las tablas nuevas; verificar que los enlaces relativos resuelvan.
- [ ] 6.3 Documentar que el parser depende del formato de texto de COROS y que el payload crudo permite reprocesar; verificar que la nota quede en `docs/` o en el módulo.

## 7. Verificación final

- [ ] 7.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 7.2 Levantar `docker compose up -d db api`, aplicar migraciones y verificar `/health`, `/integrations/coros/status` y `GET /activities`.
- [ ] 7.3 Ejecutar `openspec validate implement-activity-sync --strict` y verificar que el cambio es válido.
- [ ] 7.4 Conectar COROS y sincronizar 7 días reales; verificar el resumen, el listado y que una segunda sincronización no duplique actividades.

## Workflow follow-up

- Archivar el cambio después de revisar la sincronización real.
- El siguiente cambio puede incorporar métricas de salud y recuperación.
