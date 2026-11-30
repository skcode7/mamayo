# Proposal

## Why

La conexión OAuth con COROS ya funciona y persiste tokens cifrados, pero la aplicación todavía no importa ningún dato. El Hito 1 necesita un historial propio de actividades y conservar los archivos FIT originales para auditoría y análisis posteriores. Sin esta capa, el dashboard, los objetivos y el análisis histórico no tienen información sobre la cual operar.

## What Changes

- Definir la interfaz `SportsDataSource` y un adaptador COROS que use el token almacenado para llamar al MCP.
- Implementar una sincronización manual de actividades por rango de días.
- Parsear la respuesta de texto de `querySportRecords` a registros normalizados.
- Descargar los archivos FIT de las actividades y guardarlos en S3 (MinIO local, Backblaze en producción).
- Guardar la respuesta cruda de COROS y vincularla con cada actividad importada.
- Persistir actividades con deduplicación por identificador externo y tipo de deporte.
- Registrar cada ejecución de sincronización con estado, conteos y error.
- Exponer endpoints de sincronización, consulta de actividades y acceso al FIT.
- No se implementan todavía salud, sueño, HRV ni planes; quedan en cambios separados.

## Capabilities

### New Capabilities

- `activities`: historial propio de actividades normalizadas, deduplicadas y consultables.
- `activity-files`: archivos FIT originales almacenados en S3, con metadatos e integridad.

### Modified Capabilities

- `integrations/coros-mcp`: se agregan el cliente MCP con token, la sincronización manual, el parseo de actividades y la descarga de FIT.

## Impact

- Nuevas tablas: `activities`, `activity_files`, `sync_runs` y `coros_raw_payload`.
- Nuevos endpoints: `POST /integrations/coros/sync`, `GET /activities` y `GET /activities/{id}/fit`.
- Nuevo módulo `app/sports/` con la interfaz `SportsDataSource`, el adaptador COROS y el parser.
- Nueva capa S3 con `boto3`; MinIO local y Backblaze en producción.
- Nuevas variables: `S3_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION`.
- Se reutiliza `CorosTokenManager` para obtener un token válido antes de llamar al MCP.
- No hay cambios en `apps/web` ni en el esquema de OAuth.
- Las respuestas crudas y los FIT son datos personales; no se exponen en la API.
