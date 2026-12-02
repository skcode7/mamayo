# Proposal

## Why

Para la primera beta pública basta con una sincronización manual visible. El worker,
las reglas horarias y la configuración automática pueden esperar. Lo que sí molesta
hoy es que el próximo workout puede mostrar una sesión ya completada si el calendario
está viejo.

## What Changes

- Agregar una sincronización manual completa que ejecute actividades con FIT y
  detalle, salud y planes/calendario.
- Exponer una acción **Sincronizar** desde el dashboard con estado de carga, resultado
  por ámbito y error.
- Mantener los endpoints y la sincronización manual actuales.
- Corregir el próximo workout para excluir sesiones `Completed` en el dashboard.
- Corregir la próxima sesión actual del análisis para excluir sesiones `Completed`.
- No agregar worker, colas, horarios automáticos, perfil, Configuración ni onboarding.
- No cambiar el prompt de análisis, el modelo ni la base de datos.

## Capabilities

### New Capabilities

- `manual-sync`: sincronización manual completa con resultado por ámbito.

### Modified Capabilities

- `dashboard`: el próximo workout SHALL excluir sesiones completadas.
- `activity-analysis-context`: la próxima sesión actual SHALL excluir sesiones
  completadas.

## Impact

- `apps/api/app/sync` o un servicio equivalente para orquestar los tres ámbitos.
- Nuevo endpoint de sincronización manual completa.
- Botón de sincronización en el dashboard y estado compartido.
- Helper compartido para el próximo workout.
- Consultas del dashboard y del contexto actual del análisis.
- Tests de sincronización manual, fallo parcial y próximo workout.
- Documentación en `docs/activities.md`, `docs/web.md` y README.
- Sin migración, sin Procrastinate y sin cambios de UI de perfil.
