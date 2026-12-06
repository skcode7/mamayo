# Proposal

## Why

Antes de generar workouts personalizados faltan cuatro piezas: configurar el modelo
desde la app, capturar preferencias de entrenamiento, conservar la estructura
disponible de los workouts planificados y construir contexto de carga/calendario. Sin
estas bases, la generación dependería de datos incompletos y de configuración manual
por API.

## What Changes

- Agregar `/settings/ai` para listar, crear, editar, habilitar, marcar default y
  eliminar modelos de IA por `use_type`, con `reasoning` y `prompt_append`.
- Agregar `DELETE /ai/models/{id}` y documentar `workout_generation` como tipo de uso
  con razonamiento bajo/medio.
- Agregar preferencias de entrenamiento al perfil:
  - Días disponibles.
  - Duración máxima por sesión.
  - Equipo disponible.
  - Deportes preferidos.
  - Restricciones o notas no médicas.
- Normalizar la estructura disponible de `queryTrainingPlanDetails` en
  `scheduled_workouts.structure`; para fuerza solo se conserva lo que COROS entrega.
- Crear un constructor de contexto para generación de workouts con:
  - Perfil, zonas de FC, FC máxima, peso y threshold pace.
  - Carga agregada de 7 y 14 días.
  - Sesiones de los próximos 7 días y huecos libres.
  - Estructura disponible o ausencia explícita de detalle.
- No generar todavía workouts ni escribir en COROS; eso corresponde a las fases 2 y 3.
- No agregar tablas de configuración general ni cambiar el análisis existente.

## Capabilities

### New Capabilities

- `web-ai-settings`: página `/settings/ai` para administrar modelos de IA.
- `workout-generation-context`: contexto de perfil, carga, calendario y estructura
  para la futura generación de workouts.

### Modified Capabilities

- `ai`: eliminación de configuraciones y proceso `workout_generation` con razonamiento
  configurable.
- `profile`: preferencias de entrenamiento en el perfil único.
- `training-plans`: estructura normalizada disponible de las sesiones planificadas.

## Impact

- `user_profile` (preferencias), `scheduled_workouts` (estructura) y migración.
- `apps/api/app/ai/` (DELETE), `apps/api/app/profile/`, `apps/api/app/plans/`,
  `apps/api/app/analysis/` o nuevo módulo de contexto.
- `apps/web/src/routes/settings/ai/`, menú de usuario y perfil.
- Tests de modelos, preferencias, parser de estructura y contexto.
- Documentación de IA, perfil, planes y web.
- Sin generación de workouts ni llamadas nuevas a un modelo en esta fase.
