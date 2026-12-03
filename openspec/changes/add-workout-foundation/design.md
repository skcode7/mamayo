# Design

## Context

Ver `proposal.md - Why`.

El análisis ya tiene contexto de semana, historial y próxima sesión, pero no de carga
agregada ni de estructura del plan. `ai_model_config` se administra por API y no tiene
UI. El perfil guarda `preferences` genéricas, sin campos de entrenamiento. Las sesiones
planificadas solo guardan nombre, deporte, duración y estado; el `Course JSON` de
`queryTrainingPlanDetails` no se persiste normalizado.

COROS no entrega detalle de fuerza: solo `sportType`. La app debe conservar ese límite
explícitamente y no inventar ejercicios.

## Goals / Non-Goals

**Goals:**

- Administrar modelos de IA desde `/settings/ai`, incluido `workout_generation`.
- Guardar preferencias de entrenamiento en el perfil.
- Persistir la estructura disponible de las sesiones planificadas.
- Construir un contexto reutilizable de perfil, carga y calendario.
- Dejar la base lista para la generación de workouts sin llamar todavía al modelo.

**Non-Goals:**

- Generar workouts, prompts de entrenamiento o llamadas a modelos en esta fase.
- Escribir, mover o eliminar sesiones en COROS.
- Crear tablas de parámetros generales.
- Interpretar notas como diagnóstico médico.
- Normalizar estructura que COROS no entrega.

## Decisions

### 1. Preferencias en una columna JSON tipada

Se agrega `user_profile.training_preferences` (JSON nullable) en la migración `0018`.
El contrato `TrainingPreferences` valida:

- `available_weekdays`: enteros 0–6, sin duplicados.
- `max_session_minutes`: 1–300.
- `equipment`: lista de valores conocidos (`gym`, `dumbbells`, `barbell`, `bands`,
  `bodyweight`, `treadmill`, `bike`).
- `preferred_sports`: lista de `running`, `strength`, `cycling`, `gym`.
- `notes`: texto libre no médico, máximo 2000 caracteres.

Se usa una columna propia en vez de `preferences` para validar y documentar el
contrato sin romper futuras preferencias genéricas.

### 2. `/settings/ai` reutiliza el CRUD existente y agrega DELETE

La ruta nueva lista los modelos por `use_type`, permite crear/editar, habilitar,
marcar default y eliminar. El formulario expone proveedor, modelo, tipo de uso, nombre,
URL base, `temperature`, `max_tokens`, `reasoning.effort` y `prompt_append`. La clave
de API no se muestra ni se edita.

Se agrega `DELETE /ai/models/{id}` al backend. Si se elimina el default, el tipo de uso
queda sin default; la UI lo muestra y no inventa uno. El menú de usuario gana
**Ajustes de IA**.

`workout_generation` se agrega a `use_types` y a las opciones de la UI. Se documenta
que el default debe usar reasoning `low` o `medium`.

### 3. Estructura de sesiones planificadas

Se agrega `scheduled_workouts.structure` (JSON nullable) en la migración `0018`.
`PlanCourse` incorpora el `Course JSON` completo y `apply_course` lo guarda. Para
running/ciclismo se conservan las fases o pasos que COROS exponga; para fuerza se
conserva lo disponible (`sportType`) y se marca la ausencia de detalle.

`ScheduledWorkoutRead` expone `structure` para que la fase de generación y el contexto
puedan usarlo. No se introduce un esquema rígido de fases todavía: se conserva el JSON
original para no perder campos que COROS agregue.

### 4. Contexto de generación separado del prompt de análisis

Se crea un módulo `workout_context` que construye un diccionario con:

- Perfil: FC máxima, zonas, peso, threshold pace.
- Ventanas de 7 y 14 días: sesiones por deporte, km de running, carga, TE, RPE y días
  consecutivos.
- Próximos 7 días: sesiones, estado, duración y disponibilidad de estructura; días
  libres.
- Actividad analizada y notas.

No se mezcla con el prompt de análisis existente. La fase 2 lo usará para decidir la
rama y armar el prompt de generación. Los valores ausentes se representan como `None`
o listas vacías, nunca como cero inventado.

### 5. Orden de implementación

La UI de modelos y las preferencias no dependen de la generación. La estructura del
plan y el contexto sí son prerequisitos de la fase 2. Por eso esta fase cierra con
tests de contrato y un contexto verificable, sin endpoint de generación.

## Risks / Trade-offs

- **Migración doble** → `0018` agrega dos columnas JSON; probar upgrade/downgrade en
  base temporal.
- **Estructura de fuerza vacía** → documentar y mostrar “sin detalle”; no inferir
  ejercicios ni pesos.
- **Carga incompleta** → sumar solo actividades con dato y marcar ausencias; no
  rellenar con estimaciones.
- **Eliminar el default** → dejar el `use_type` sin default y devolver un error claro
  en el proceso que lo necesite.
- **Alcance de la UI de modelos** → formulario acotado; no administra claves ni
  proveedores nuevos.
- **Preferencias no configuradas** → la generación futura deberá usar defaults
  explícitos o pedir completarlas.
- **Soporte de fuerza creada por MCP no confirmado** → probar en la fase 2 si un
  workout de fuerza creado desde MCP se puede actualizar con `updateWorkoutDetails`,
  `updateScheduledWorkout` o `updateTrainingPlan`; si no, limitar la escritura a
  running/ciclismo/trail y usar **Abrir COROS**.

## Migration Plan

1. Crear migración `0018` con `training_preferences` y `structure`; probar upgrade y
   downgrade.
2. Implementar contratos, repositorios y endpoints de preferencias y estructura.
3. Agregar DELETE de modelos y la ruta `/settings/ai`.
4. Implementar el contexto agregado y sus tests.
5. Documentar y verificar `pnpm check`, `pnpm build` y `uv run pytest`.
6. Rollback: eliminar las columnas nuevas; el análisis y el dashboard siguen
   funcionando sin preferencias ni estructura.

## Open Questions

Ninguna.
