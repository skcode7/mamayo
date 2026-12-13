# Design

## Context

Ver `proposal.md`. Hoy `app/workout_context/` arma perfil, carga de 7 y 14 días,
próximos 7 días y estructura, pero no tiene consumidores. `AIModelRepository` y el
proveedor de IA ya resuelven un modelo por `use_type`. `NextWorkoutCard` solo muestra
`training.upcoming[0]` y, si no hay sesión, dice “Sin sesión planificada”.

El backend no tiene worker obligatorio para esta fase y la generación se puede pedir de
forma síncrona: es una sola llamada al modelo con un prompt acotado.

## Goals / Non-Goals

**Goals:**

- Generar una propuesta útil y accionable a partir del contexto real.
- Mostrarla en Inicio y permitir aprobar o descartar.
- Persistir la decisión sin escribir en COROS.
- Fallar de forma clara si falta configuración o el modelo responde mal.

**Non-Goals:**

- Crear, mover o eliminar sesiones en COROS.
- Crear sesiones locales en `scheduled_workouts`.
- Generación automática en segundo plano o notificaciones push.
- Historial largo de sugerencias o analítica de aceptación.
- Ajuste fino con retroalimentación de sesiones anteriores generadas por la app.

## Decisions

### 1. Generación síncrona bajo demanda

`POST /workouts/suggestions` construye el contexto, llama al proveedor y responde con la
sugerencia guardada. Es una sola llamada y el usuario está esperando; un worker agrega
complejidad sin beneficio para esta fase. La llamada usa el modelo default de
`workout_generation` y su `prompt_append`.

Alternativa descartada: job asíncrono con Procrastinate. Añade polling a la UI y no
mejora la latencia de una llamada única.

### 2. Respuesta estructurada y validada

El prompt pide JSON con un contrato fijo:

```json
{
  "sport": "running",
  "title": "Rodaje suave",
  "duration_seconds": 2700,
  "intensity": "Z2",
  "summary": "…",
  "phases": [
    {"kind": "warmup", "duration_seconds": 600, "intensity": "Z1", "target": "10:00"},
    {"kind": "work", "distance_meters": 5000, "intensity": "Z2", "target": "5 km"}
  ],
  "rationale": "…"
}
```

La respuesta se valida con Pydantic. Si no es JSON válido o incumple el contrato, se
guarda un registro `failed` con el error y se responde `502`. No se sanea el texto con
expresiones regulares ni se “arregla” una respuesta rota.

Los deportes permitidos son `running`, `trail`, `cycling`, `strength` y `gym_cardio`.
Para fuerza no se piden ejercicios ni pesos: solo bloques y duración.

### 3. Persistencia y estados

Tabla `workout_suggestion`:

| Campo | Uso |
|---|---|
| `target_date` | Día propuesto |
| `status` | `pending`, `approved`, `dismissed`, `failed`, `superseded` |
| `sport`, `title`, `summary`, `rationale` | Contenido visible |
| `duration_seconds`, `intensity` | Resumen |
| `phases` | Lista JSON validada |
| `scheduled_workout_id` | Sesión local creada al aprobar |
| `model_config_id`, `provider`, `model` | Trazabilidad del modelo |
| `prompt` | Prompt enviado, para auditoría |
| `error` | Motivo si falló |
| `input_tokens`, `output_tokens` | Uso del proveedor |
| `created_at`, `decided_at` | Fechas |

Al generar para una fecha, la pendiente anterior pasa a `superseded` en la misma
transacción. Aprobar o descartar exige estado `pending`; si no, `409`.

Alternativa descartada: guardar solo en memoria o en el cliente. Se pierde la decisión y
no hay trazabilidad.

### 4. Aprobación crea una sesión local, no una de COROS

Aprobar crea una fila en `scheduled_workouts` con:

- `origin = 'app'`.
- `external_key = 'suggestion:<suggestion_id>'`, estable e idempotente.
- `date = target_date`, `name = title`, `sport_type` mapeado desde el deporte de la
  propuesta, `estimated_seconds = duration_seconds`.
- `status = 'Planned'`.
- `structure = {"source": "suggestion", "phases": [...]}`, sin `sections`, para que no
  se confunda con un plan de COROS.

La sugerencia guarda `scheduled_workout_id`. La aprobación se ejecuta en una sola
transacción: si la creación falla, la sugerencia sigue `pending`. Si se reintenta con el
mismo `external_key`, se reutiliza la sesión y no se duplica.

`sync` de COROS solo hace upsert por `external_key` de COROS; nunca borra filas, así que
conserva las sesiones `origin='app'`. La fase 3 las detecta por ese campo y por el
vínculo con la sugerencia para crear el workout en COROS.

Alternativa descartada: escribir directo en COROS al aprobar. Requiere validar la
escritura, el deporte y el plan; se deja para la fase 3 con una acción separada.

### 5. Elegibilidad de la sugerencia

La tarjeta aparece cuando no hay `ScheduledWorkout` para el día siguiente local (o para
la fecha objetivo) con estado distinto de `Completed`. También aparece si ya existe una
sugerencia `pending` o `approved` para esa fecha, para que el usuario pueda verla o
regenerarla. Si hay una sesión planificada, se muestra **Próximo workout** y no se ofrece
sugerencia.

El endpoint de generación valida la misma regla y responde `409` si ya hay sesión. Esto
evita que la UI y la API discrepen.

### 6. Inicio y componente

La tarjeta `WorkoutSuggestionCard.svelte` recibe la sugerencia y callbacks. La lógica de
red vive en `+page.svelte`, junto al resto del resumen. Estados: sin sugerencia,
generando, pendiente, aprobada, descartada y error de configuración. La tarjeta no abre
un modal; muestra las fases en una lista compacta y las acciones en una fila.

Al generar, se refresca el resumen para que la tarjeta no dependa de estado duplicado.
Aprobar y descartar actualizan la tarjeta con la respuesta de la API.

### 7. Sin escritura en COROS

Aprobar crea una sesión local marcada como `origin='app'`, pero no escribe en COROS. El
calendario de la app puede contener sesiones que COROS todavía no conoce; se distinguen
visualmente y la fase 3 las usará para crear el workout en COROS. La correspondencia
actividad↔workout ignora la estructura de sugerencia porque no tiene `sections`.

## Risks / Trade-offs

- **El modelo devuelve JSON inválido** → se valida, se guarda `failed` y se informa
  `502`; el usuario puede regenerar.
- **Sugerencias poco útiles** → el prompt incluye carga, preferencias y calendario, y la
  justificación debe citar esos datos; se puede ajustar `prompt_append` sin tocar código.
- **Costo por regeneraciones** → se limita a una pendiente por fecha y se reemplaza la
  anterior; no hay generación automática.
- **Sesión local que COROS no conoce** → se marca `origin='app'`, se distingue en la UI y
  la fase 3 la crea en COROS; el sync nunca la borra.
- **Fuerza sin detalle** → el contrato prohíbe ejercicios y pesos; solo bloques.
- **Latencia del proveedor** → el endpoint tiene timeout del adaptador existente y la UI
  muestra carga; no hay reintento automático para no duplicar costo.

## Migration Plan

1. Migración `0022_workout_suggestion` con la tabla, el vínculo a la sesión local y
   `scheduled_workouts.origin`.
2. Contratos, repositorio y servicio con pruebas de estados y fallos.
3. Endpoints y pruebas de configuración ausente, sesión existente y JSON inválido.
4. Tarjeta en Inicio y verificación en 360 px/escritorio.
5. Documentación y despliegue de API y PWA.
6. Rollback: quitar la tabla, la columna `origin` y la tarjeta; las sesiones locales
   creadas se pueden eliminar aparte. No hay cambios en COROS.

## Open Questions

Ninguna bloqueante. La creación real de la sesión en COROS queda para la fase 3.
