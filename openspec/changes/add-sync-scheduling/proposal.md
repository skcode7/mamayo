# Proposal

## Why

La sincronización con COROS sigue siendo manual. Si el usuario no pulsa el botón, el
calendario y el próximo workout quedan viejos: el 2-dic aparecía como pendiente
aunque ya estaba completado. Hace falta una configuración de sincronización
automática y un lugar estable para revisarla y ejecutarla a mano.

## What Changes

- Agregar un **worker con cola** (Procrastinate sobre PostgreSQL) para ejecutar
  sincronizaciones automáticas.
- Sembrar una configuración inicial:
  - Lunes a viernes: 06:00 y 11:00.
  - Sábado y domingo: cada hora desde 08:00 hasta 11:00.
- Permitir editar días, horas y estado de cada regla desde **Configuración**.
- Sincronizar **todo** en cada ejecución: actividades con FIT y detalle, salud y
  planes/calendario.
- Evitar ejecuciones duplicadas y sincronizaciones simultáneas.
- Agregar un perfil mínimo (`/profile`) con una sección **Configuración**:
  - Reglas de sincronización.
  - Sincronización manual.
  - Último estado y próximas ejecuciones.
- Mostrar el próximo workout **no completado** en el home y en el análisis, para que
  no aparezca una sesión ya hecha.
- Mantener la sincronización manual actual y reutilizarla desde Configuración.
- No agregar autenticación ni multiusuario en este cambio.

## Capabilities

### New Capabilities

- `sync-scheduling`: reglas configurables, worker en cola, ejecución idempotente y
  estado de las sincronizaciones automáticas.
- `web-profile`: perfil mínimo con la sección de configuración de sincronización.

### Modified Capabilities

- `dashboard`: el próximo workout SHALL excluir sesiones completadas.
- `activity-analysis-context`: la próxima sesión actual SHALL excluir sesiones
  completadas.

## Impact

- Dependencia `procrastinate` y proceso `worker` en Docker Compose.
- Migración para reglas, ejecuciones programadas y tablas de Procrastinate.
- Endpoints de configuración y estado de sincronización.
- Servicio de worker y tarea de sincronización completa.
- Nueva ruta `/profile` con Configuración.
- Ajuste en las consultas de próximo workout del dashboard y del análisis.
- Tests de reglas, idempotencia, worker, endpoints, perfil y próximo workout.
- Documentación en `docs/sync-scheduling.md`, `docs/web.md` y README.
- Sin cambios en proveedores de IA, FIT ni en el prompt de análisis.
