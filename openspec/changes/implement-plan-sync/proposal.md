# Proposal

## Why

Con actividades y salud sincronizadas, falta el contexto de planificación: qué planes hay, qué sesiones están agendadas y cómo se relacionan con la ejecución. Sin planes y calendario, el coach no puede evaluar cumplimiento ni proponer ajustes sobre la planificación real.

## What Changes

- Sincronizar manualmente la biblioteca de planes de entrenamiento de COROS.
- Importar el calendario de sesiones agendadas por rango de fechas.
- Importar el detalle de los planes activos, con fases y sesiones.
- Guardar la respuesta cruda de cada herramienta y normalizar planes y sesiones.
- Registrar cada sincronización con `scope: plans`.
- Exponer endpoints de consulta de planes y calendario.
- No se escriben planes ni se modifican sesiones en COROS.

## Capabilities

### New Capabilities

- `training-plans`: planes, fases, sesiones agendadas y su relación con el calendario.

### Modified Capabilities

- `integrations/coros-mcp`: se agregan las herramientas de planes y calendario y la sincronización manual del scope `plans`.

## Impact

- Nuevas tablas: `training_plans` y `scheduled_workouts`.
- Nuevos endpoints: `POST /integrations/coros/sync/plans`, `GET /training-plans` y `GET /training-schedule`.
- Nuevo módulo `app/plans/` con cliente, parser y servicio de sincronización.
- Reutiliza `coros_raw_payload` y `sync_runs` de los cambios anteriores.
- Sin dependencias nuevas.
- No hay cambios en `apps/web` ni en el esquema de actividades o salud.
