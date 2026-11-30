# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear los modelos `Activity`, `ActivityFile`, `CorosRawPayload` y `SyncRun` (con `scope`), con restricción única `(external_id, sport_type)` y relación actividad-archivo; verificar que importen y que las columnas esperadas existan.
- [x] 1.2 Crear la migración de Alembic para las cuatro tablas; verificar `alembic upgrade head` y `alembic downgrade base` contra PostgreSQL en Docker.
- [x] 1.3 Implementar el repositorio de actividades con upsert, listado paginado, filtros por fecha/deporte e indicador `has_fit_file`; verificar con tests de creación, actualización y deduplicación.
- [x] 1.4 Implementar el repositorio de archivos con búsqueda por actividad, registro de metadatos y borrado lógico si el objeto desaparece; verificar con tests.

## 2. Parser de actividades

- [x] 2.1 Implementar conversión de duración (`H:MM:SS`), distancia (`km`), ritmo (`/km`), fechas y timestamps Unix a unidades canónicas; verificar con tests unitarios.
- [x] 2.2 Implementar el parser de bloques de `querySportRecords` con campos opcionales para running, fuerza y disciplinas sin distancia; verificar con fixtures sintéticos.
- [x] 2.3 Manejar bloques malformados sin abortar el resto y contar los omitidos; verificar con un fixture con un bloque inválido.
- [x] 2.4 Documentar el formato esperado y sus limitaciones en el módulo del parser; verificar que los fixtures no contengan datos personales reales.

## 3. Fuente de datos COROS

- [x] 3.1 Definir el protocolo `SportsDataSource` y el registro `ActivityRecord`; verificar que el parser y el adaptador COROS lo implementen.
- [x] 3.2 Implementar `CorosMCPDataSource` con el SDK `mcp<2`, token Bearer y `querySportRecords`; verificar con un tool caller falso los casos de éxito y error.
- [x] 3.3 Reintentar una vez si el MCP responde `401` después de renovar el token; verificar con un fake que el segundo intento usa el token nuevo.
- [x] 3.4 Conservar el resultado crudo de `querySportRecords` y asociarlo a la sincronización; verificar que el payload guardado sea el JSON completo.
- [x] 3.5 Implementar la consulta de URLs de FIT con `queryActivityFitFileDownloadUrls` por actividad, con un máximo de 50 por sincronización; verificar con un fake el parseo de URLs y el caso sin archivos.

## 4. Almacenamiento S3

- [x] 4.1 Implementar la configuración S3 y el cliente `boto3` con verificación/creación del bucket local; verificar con un cliente S3 falso y con MinIO.
- [x] 4.2 Subir el FIT a `coros/fit/{sport_type}/{external_id}.fit` calculando tamaño y SHA-256; verificar que el objeto y los metadatos coincidan.
- [x] 4.3 Hacer idempotente la descarga: omitir si el registro y el objeto existen, y volver a descargar si el objeto falta; verificar ambos casos con fakes.
- [x] 4.4 Generar una URL firmada de corta duración para descargar el FIT; verificar que no se persista ni se registre en logs.
- [x] 4.5 Agregar MinIO a `docker-compose.yml`, las variables S3 a `.env.example` y la verificación del bucket; verificar `docker compose config` y una subida local.

## 5. Servicio de sincronización

- [x] 5.1 Implementar `SyncService` para orquestar token, consulta, parseo, payload crudo y upsert de actividades; verificar con un data source falso.
- [x] 5.2 Registrar `SyncRun` con `scope`, estado, días, encontrados, creados, actualizados, omitidos y error; verificar los conteos en una sincronización exitosa.
- [x] 5.3 Garantizar idempotencia: dos sincronizaciones del mismo rango no duplican actividades y actualizan campos cambiados; verificar con un test de doble ejecución.
- [x] 5.4 Orquestar la descarga de FIT después de las actividades y actualizar los conteos `files_downloaded`, `files_skipped`, `files_failed`; verificar con un fake de S3 y COROS.
- [x] 5.5 Manejar cuota agotada, error de red y S3 sin configurar sin abortar las actividades; verificar que el resumen registre advertencias.
- [x] 5.6 Manejar ausencia de conexión, error del MCP y fallo de parseo; verificar los códigos de error y que la ejecución quede fallida sin filtrar tokens.

## 6. Endpoints

- [x] 6.1 Implementar `POST /integrations/coros/sync` con `days` entre 1 y 90 y respuesta de resumen; verificar `200`, `409` sin conexión, `422` rango inválido y `502` error del MCP.
- [x] 6.2 Implementar `GET /activities` con `limit`, `offset`, `from`, `to` y `sport_type`, incluyendo `has_fit_file`; verificar paginación, orden descendente y total.
- [x] 6.3 Implementar `GET /activities/{id}/fit` con URL firmada o `404`; verificar ambos casos.
- [x] 6.4 Verificar que ni el listado, ni la sincronización, ni el endpoint de FIT expongan payloads crudos, claves S3, tokens o secretos.

## 7. Documentación

- [x] 7.1 Actualizar `README.md` con los endpoints de sincronización, consulta y FIT, y un ejemplo de uso; verificar que las rutas coincidan con la API.
- [x] 7.2 Actualizar `apps/api/README.md` con el flujo de sincronización, las tablas nuevas y S3; verificar que los enlaces relativos resuelvan.
- [x] 7.3 Documentar en `docs/` la configuración de MinIO/Backblaze, la cuota de 50 FIT por 24 h y la dependencia del formato de texto; verificar que los comandos sean correctos.

## 8. Verificación final

- [x] 8.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 8.2 Levantar `docker compose up -d db minio api`, aplicar migraciones y verificar `/health`, `/integrations/coros/status`, `GET /activities` y una subida de prueba a S3.
- [x] 8.3 Ejecutar `openspec validate implement-activity-sync --strict` y verificar que el cambio es válido.
- [x] 8.4 Conectar COROS y sincronizar 7 días reales; verificar el resumen, las actividades, al menos un FIT en S3 y que una segunda sincronización no duplique actividades ni archivos.

## Workflow follow-up

- Archivar el cambio después de revisar la sincronización real y la subida a S3.
- Los cambios siguientes implementan salud/sueño/HRV y planes/calendario.
