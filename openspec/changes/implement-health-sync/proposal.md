# Proposal

## Why

La aplicación ya puede importar actividades y conservar sus FIT, pero el Hito 1 también requiere el contexto de recuperación y bienestar. Sin salud diaria, sueño, HRV, frecuencia cardíaca y estrés, el coach y los análisis no pueden relacionar carga de entrenamiento con recuperación.

## What Changes

- Sincronizar manualmente los indicadores de salud disponibles en COROS.
- Importar salud diaria, sueño, HRV, frecuencia cardíaca, estrés y recuperación.
- Guardar la respuesta cruda de cada herramienta y normalizar los indicadores diarios clave.
- Respetar los límites de 7 días de algunas herramientas dividiendo el rango en ventanas.
- Registrar cada sincronización con `scope: health` y sus conteos.
- Exponer endpoints de sincronización y consulta de salud diaria y HRV.
- No se implementan planes, UI ni interpretación médica.

## Capabilities

### New Capabilities

- `health`: historial propio de salud diaria, sueño, HRV, frecuencia cardíaca, estrés y recuperación.

### Modified Capabilities

- `integrations/coros-mcp`: se agregan las herramientas de salud y la sincronización manual del scope `health`.

## Impact

- Nuevas tablas: `health_daily` y `health_timeseries`.
- Nuevos endpoints: `POST /integrations/coros/sync/health`, `GET /health/daily` y `GET /health/hrv`.
- Nuevo módulo `app/health/` con clientes, parser y servicio de sincronización.
- Reutiliza `coros_raw_payload` y `sync_runs` del cambio de actividades.
- Sin dependencias nuevas.
- No hay cambios en `apps/web` ni en el esquema de actividades.
