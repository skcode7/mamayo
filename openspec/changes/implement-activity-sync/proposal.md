# Proposal

## Why

La conexión OAuth con COROS ya funciona y persiste tokens cifrados, pero la aplicación todavía no importa ningún dato. El Hito 1 necesita un historial propio de actividades: sin sincronización manual, el dashboard, los objetivos y el análisis histórico no tienen información sobre la cual operar.

## What Changes

- Definir la interfaz `SportsDataSource` y un adaptador COROS que use el token almacenado para llamar al MCP.
- Implementar una sincronización manual de actividades por rango de días.
- Parsear la respuesta de texto de `querySportRecords` a registros normalizados.
- Guardar la respuesta cruda de COROS y vincularla con cada actividad importada.
- Persistir actividades con deduplicación por identificador externo y tipo de deporte.
- Registrar cada ejecución de sincronización con estado, conteos y error.
- Exponer un endpoint de sincronización y otro de consulta de actividades.
- No se implementa todavía la sincronización de salud, sueño, HRV, planes ni la PWA.

## Capabilities

### New Capabilities

- `activities`: historial propio de actividades normalizadas, deduplicadas y consultables.

### Modified Capabilities

- `integrations/coros-mcp`: se agregan el cliente MCP con token, la sincronización manual y el parseo de actividades.

## Impact

- Nuevas tablas: `activities`, `sync_runs` y `coros_raw_payload`.
- Nuevos endpoints: `POST /integrations/coros/sync` y `GET /activities`.
- Nuevo módulo `app/sports/` con la interfaz `SportsDataSource`, el adaptador COROS y el parser.
- Se reutiliza `CorosTokenManager` para obtener un token válido antes de llamar al MCP.
- Sin dependencias nuevas: `mcp<2`, `httpx` y SQLAlchemy ya están instalados.
- No hay cambios en `apps/web` ni en el esquema de OAuth.
- Las respuestas crudas son datos personales; quedan en PostgreSQL y no se exponen en la API.
