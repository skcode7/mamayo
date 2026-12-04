# Design

## Context

Ver `proposal.md - Why`.

Las notas de actividad (`activity_notes`) son texto libre sin tipo. El prompt de análisis
las trata todas como "Intención declarada". El detalle de ejercicios sale de
`activity_fit_metrics.sets` (bloque `trabajo`). Los subtipos de ejercicio a veces vienen
vacíos; la categoría siempre viene. COROS solo da un esfuerzo percibido por sesión, así
que una decisión por ejercicio requiere notas por ejercicio.

## Goals / Non-Goals

**Goals:**

- Separar intención y retroalimentación de la sesión.
- Enviar la retroalimentación al análisis en una sección clara.
- Mostrar la tabla de ejercicios en la pantalla de análisis.
- Guardar retroalimentación por ejercicio con una clave estable por actividad.

**Non-Goals:**

- Historial entre sesiones, peso habitual o progresión (cambio B).
- Biblioteca de workouts, indicaciones de ejecución o animaciones (cambio C y futuro).
- Escritura en COROS.
- Cambios en la extracción FIT o en la sincronización.

## Decisions

### 1. Tipo de nota como columna `kind`

Se agrega `activity_notes.kind` (`intention` o `feedback`), no nulo, con valor por
defecto `intention`. Así las notas existentes quedan válidas sin reescritura.

Alternativa descartada: tabla separada para retroalimentación. Duplicaría CRUD y listado
sin beneficio, porque ambas son textos ligados a la actividad.

`POST /activities/{id}/notes` acepta `kind` opcional con valores `intention` o
`feedback`. Cualquier otro valor responde `422`.

### 2. Retroalimentación de sesión como nota `feedback`

La retroalimentación general se escribe como nota de tipo `feedback` desde la pantalla de
análisis o la de notas. Se envía al prompt en su propia sección. No reemplaza la
intención declarada.

### 3. Retroalimentación por ejercicio en tabla propia

Nueva tabla `activity_exercise_feedback`:

- `id`, `activity_id` (FK con borrado en cascada), `exercise_key` (texto, máximo 128),
  `content` (texto no vacío, máximo 2000), `created_at`, `updated_at`.
- Restricción única `(activity_id, exercise_key)`.

Clave: `categoría:subtipo`, con subtipo vacío si COROS no lo entregó. Los sets de trabajo
se agrupan por esa clave, así que cada ejercicio ocupa una sola fila por sesión.

Endpoints:

- `GET /activities/{id}/exercises` devuelve una fila por ejercicio de trabajo con sus
  métricas y su retroalimentación.
- `GET /activities/{id}/exercise-feedback` devuelve las entradas de la actividad.
- `PUT /activities/{id}/exercise-feedback/{exercise_key}` crea o reemplaza el texto. La
  clave debe existir en la sesión; si no, responde `404`. Texto vacío borra la entrada y
  responde `204`.

### 4. Prompt con secciones separadas

El bloque "Contexto de la sesión" muestra dos subsecciones:

- **Intención declarada:** notas `intention`.
- **Retroalimentación del usuario:** notas `feedback`.

Debajo de la tabla de ejercicios de fuerza va una sección **Retroalimentación por
ejercicio** con el texto de cada ejercicio que lo tenga. La instrucción final pide
considerar esa retroalimentación para la próxima sesión, sin inventar ejercicios ni
cargas.

### 5. Pantalla de análisis

El diálogo de análisis se organiza en:

1. Último análisis y botón de generar o regenerar.
2. Tabla de ejercicios de fuerza, con series, repeticiones, peso, tiempo, descanso, FC y
   campo de retroalimentación por fila.
3. Campo de **Retroalimentación de la sesión**.

Para actividades sin FIT parseado, la tabla muestra "sin detalle de series". El campo de
retroalimentación sigue disponible.

El campo por fila guarda con `PUT` al salir del campo y muestra el estado sin recargar la
pantalla.

## Risks / Trade-offs

- **Migración de notas** → el valor por defecto mantiene las notas existentes; probar
  upgrade y downgrade en base temporal.
- **Claves de ejercicio inestables** → si COROS cambia subtipos, la retroalimentación
  antigua queda sin vincular. Se conserva el texto y se muestra en la actividad.
- **Retroalimentación larga o con datos sensibles** → límite de 2000 caracteres por
  ejercicio; se guarda igual que las demás notas.
- **Costo de tokens** → la retroalimentación aumenta el prompt; el límite de caracteres
  lo acota.
- **Conflicto de numeración** → el cambio `add-workout-foundation` planeó la migración
  `0018`. Este cambio la toma primero; al implementar la fase 1 de foundation hay que
  renumerarla a `0019`.

## Migration Plan

1. Migración `0018_analysis_inputs`: columna `kind` y tabla de retroalimentación.
2. Actualizar modelos, notas, prompt y endpoints.
3. Implementar la pantalla de análisis y el cliente tipado.
4. Documentar y verificar `uv run pytest`, `pnpm check`, `pnpm build`.
5. Rollback: revertir la migración elimina `kind` y la tabla nueva; el análisis vuelve a
   su prompt anterior y las notas siguen siendo texto.

## Open Questions

Ninguna.
