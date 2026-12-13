# Proposal

## Why

La app ya reúne perfil, preferencias, carga reciente, calendario y estructura de
workouts, pero cuando no hay una sesión planificada para el día siguiente no propone
nada: el usuario solo ve “Sin sesión planificada”. La generación de workouts quedó como
fase 2 y hoy no existe el servicio que use el modelo configurado.

## What Changes

- Generar una **sugerencia de workout** para el día siguiente cuando no haya una sesión
  planificada, con el modelo default de `workout_generation` y el contexto existente.
- Devolver una propuesta estructurada: deporte, duración, fases con objetivo e
  intensidad, y una justificación breve.
- Guardar la sugerencia con su estado: `pending`, `approved`, `dismissed` o `superseded`.
- Permitir **Aprobar**, **Descartar** y **Regenerar** desde Inicio.
- Al aprobar, crear una **sesión local** en `scheduled_workouts` con la propuesta, marcada
  como generada por la app, y mostrarla como próximo workout.
- La fase 3 tomará esa sesión local para crear el workout en COROS; en esta fase no se
  escribe en COROS.
- El sync de COROS no SHALL sobrescribir ni duplicar las sesiones locales.
- Mostrar la tarjeta **Sugerencia de workout** en Inicio solo cuando no hay una sesión
  planificada dentro del horizonte inmediato o cuando existe una sugerencia pendiente.
- Si falta el modelo o la clave del proveedor, informar que la sugerencia no está
  configurada y no inventar una propuesta.
- No generar automáticamente en segundo plano: la generación se pide desde la UI.

## Capabilities

### New Capabilities

- `workout-suggestion`: generación, persistencia, aprobación y descarte de una
  sugerencia de workout con contexto real y sin escritura en COROS.

### Modified Capabilities

- `training-plans`: sesiones locales generadas por la app y protección frente al sync.
- `web-dashboard`: Inicio muestra la tarjeta de sugerencia y sus acciones.

## Impact

- Nueva tabla `workout_suggestion` y migración.
- `scheduled_workouts.origin` para distinguir sesiones de COROS de las generadas por la
  app, y vínculo desde la sugerencia a la sesión creada.
- `apps/api/app/workout_suggestion/` (schemas, repositorio, prompt, servicio, router).
- Reutiliza `app/workout_context/`, `AIModelRepository`, el proveedor de IA y
  `ScheduleRepository`.
- `apps/web/src/routes/+page.svelte` y un componente de tarjeta.
- Tests de contexto, prompt, servicio, endpoints, sync y UI.
- Documentación de IA, planes, dashboard y sugerencias.
- Sin escrituras en COROS, sin worker y sin dependencias nuevas.
