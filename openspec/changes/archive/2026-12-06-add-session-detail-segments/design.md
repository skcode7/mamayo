# Design

## Context

Ver `proposal.md - Why`. Hoy `GET /activities/{id}/exercises` solo lee
`activity_fit_metrics.sets`; los laps de running/ciclismo se guardan pero no se exponen
con fases ni notas. El sync de planes llama `queryTrainingPlanDetails` solo para planes
activos y no consulta `queryScheduledWorkoutDetails` para workouts sueltos, por lo que
`structure` queda nulo en esos casos. Para gym cardio el FIT tiene una serie de FC por
segundo que el parser descarta; el 30-nov solo aporta FC (56–89 ppm), sin distancia,
cadencia ni sets.

La spec vigente de `activity-fit-metrics` prohíbe etiquetar fases por la posición del
lap. Este cambio mantiene esa regla: las etiquetas de fase salen del `Course JSON`
planificado y, sin plan, los laps se muestran como laps medidos.

## Goals / Non-Goals

**Goals:**

- Importar el `Course JSON` de workouts sueltos de running, trail y ciclismo.
- Exponer un detalle de sesión unificado con segmentos y retroalimentación por segmento.
- Extraer y mostrar la FC por minuto de gym cardio.
- Incluir fases, laps y FC en el prompt de análisis.
- Reparsear FIT antiguos cuando cambie la versión del parser.

**Non-Goals:**

- Escribir, mover o eliminar workouts en COROS.
- Inferir fases, distancia, ritmo, zonas o ejercicios que no existan.
- Agregar una librería de gráficos o dependencias nuevas.
- Expandir grupos de intervalos en una fila por repetición.
- Cambiar el endpoint existente `/activities/{id}/exercises`.

## Decisions

### 1. Importar workouts sueltos dentro del sync de planes

`ScheduleRecord` gana `sport_type` y `structure` opcionales. Después de parsear
`queryTrainingSchedule`, el data source de planes consulta
`queryScheduledWorkoutDetails(date, idInPlan)` solo para las sesiones sin `Plan ID`
(workouts sueltos) del rango y extrae el `Course JSON`. El JSON se guarda completo en
`scheduled_workouts.structure` y el `sportType` del curso en `sport_type`.

Se reutiliza el sync de planes en vez de crear otro: el calendario ya se importa ahí y
el coste son unas pocas llamadas MCP por rango. Los workouts de plan siguen usando
`queryTrainingPlanDetails`.

El parser del detalle busca `Course JSON:` y extrae el objeto con conteo de llaves, no
con una expresión regular codiciosa, para tolerar JSON de varias líneas. Si no hay JSON,
la estructura queda nula. El upsert solo escribe `structure` cuando llega un valor, para
que una re-sincronización sin detalle no borre el anterior.

Alternativa descartada: importar la librería completa de workouts con
`queryWorkoutLibrary`. No resuelve la fecha ni la sesión ejecutada y agrega llamadas.

### 2. Correspondencia actividad ↔ workout

Se busca una `ScheduledWorkout` con la fecha local de la actividad (zona horaria del
perfil) y un deporte compatible:

| Plan (`sportType`) | Actividad (`sport_type`) |
|---|---|
| 1 running | 100, 102–105 |
| 5 trail | 101 |
| 2 cycling | 200–209 (incluye Gravel) |

Si hay exactamente una candidata con estructura, se usa. Si hay cero o más de una, se
ignoran las fases y se devuelven los laps medidos. No se elige por nombre ni por
duración para evitar asociaciones erróneas.

Alternativa descartada: emparejar por cercanía de duración o distancia. Puede acertar
en sesiones normales, pero falla con dobles sesiones y no es verificable.

### 3. Segmentos y etiquetas

Se crea un módulo de detalle de sesión que devuelve una lista de segmentos:

- **Fuerza:** se reutilizan `work_groups` y `group_summary`; `kind=exercise`,
  `key=categoría:subtipo`.
- **Fases:** cada sección plana del `Course JSON` produce `kind=phase` y
  `key=phase:<índice>`. La etiqueta sale de `sectionType` y objetivo:
  - 1 calentamiento, 2 entrenamiento, 3 recuperación, 4 enfriamiento.
  - distancia `7,00 km`; tiempo `10:00`; desnivel `120 m`; modo libre `Libre`.
  - calentamiento/recuperación/enfriamiento anteponen su nombre al objetivo.
- **Grupos de intervalos:** un solo segmento con `reps` y el resumen de sus miembros
  (`8 × 400 m`), sin expandir repeticiones.
- **Laps medidos:** `kind=lap`, `key=lap:<message_index>` (o el índice de la lista si
  falta), etiqueta `Lap N`; distancia, tiempo, ritmo/velocidad y FC.

Las fases planificadas se emparejan con laps medidos en orden y uno a uno:

- Distancia: tolerancia `max(10 % del objetivo, 200 m)`.
- Tiempo: tolerancia `max(10 % del objetivo, 60 s)`.
- Si no hay coincidencia, la fase conserva su objetivo sin métricas medidas.
- Los laps sobrantes se agregan al final como laps medidos, para no ocultar datos.

Nunca se usa la posición del lap para llamarlo calentamiento o enfriamiento.

### 4. Endpoint nuevo y retroalimentación reutilizada

Se agrega `GET /activities/{id}/session-detail` con:

```json
{
  "activity_id": 11,
  "sport": "running",
  "source": "planned",
  "segments": [
    {"key": "phase:0", "kind": "phase", "label": "Calentamiento · 10:00", "target": {}, "measured": {}, "feedback": null}
  ],
  "heart_rate": null
}
```

`source` es `planned`, `fit`, `strength` o `none`. Cada segmento incluye `target` y
`measured` como objetos anidados con los campos disponibles; los ausentes son `null`.

La retroalimentación sigue en `activity_exercise_feedback`. El endpoint
`PUT /activities/{id}/exercise-feedback/{key}` amplía su validación para aceptar las
claves del detalle de sesión (`categoría:subtipo`, `phase:<n>`, `lap:<n>`). Se mantiene
la ruta y la tabla para no duplicar almacenamiento; la documentación explica que ahora
es retroalimentación por segmento. Si el plan cambia, las claves `phase:<n>` se remapean
por posición; las notas existentes se conservan por índice.

Alternativa descartada: tabla nueva. Duplica el CRUD y obliga a migrar datos sin aportar
un comportamiento distinto.

### 5. FC de gym cardio por minuto

El parser agrega a cada registro de FC un bucket por minuto:
`{"at": "...", "samples": n, "avg": x, "min": y, "max": z}`. La serie se guarda en una
columna JSON nueva `activity_fit_metrics.series`; no se guarda la serie por segundo.

La distribución por zonas se calcula al leer con `compute_hr_zones(profile.max_hr)` y
los segundos de cada bucket. Sin FC máxima, las zonas quedan nulas y se conservan los
buckets. Para UI y prompt, si hay más de 40 buckets se agrupan en ventanas de 5 minutos.

`PARSER_VERSION` sube a 2. El sync y el backfill reparsan una actividad `parsed` cuando
su versión guardada es anterior, releyendo el FIT de S3. Así la serie aparece sin
esperar una descarga nueva de COROS.

Alternativa descartada: calcular la serie desde el FIT en cada request. Requiere leer S3
y parsear el archivo en la ruta de análisis.

### 6. UI de análisis adaptativa

El diálogo de `/activities` deja de depender solo de `fetchSessionExercises` y usa
`fetchSessionDetail`. La sección muestra:

- Fuerza: tabla/cards actuales con notas por ejercicio.
- Running/trail/ciclismo: tabla/cards de fases o laps con objetivo, métricas medidas y
  notas por segmento.
- Gym cardio: resumen de FC, barras de zonas y buckets por minuto; sin distancia/ritmo.
- Vacío: “sin detalle de la sesión”.

La gráfica de FC se hace con barras CSS sobre los buckets, sin librería nueva. En móvil
se usan tarjetas; en escritorio, tabla. Se conservan los estados de carga, error y
reintento, y el foco visible.

### 7. Prompt de análisis

`analysis/prompt.py` agrega bloques para fases planificadas, laps medidos y FC. Las
fases se listan con su etiqueta y objetivo; los laps se mantienen con la tabla actual.
Para gym cardio se envían resumen, zonas y buckets de 5 minutos, y se indica que no hay
distancia ni ritmo. La retroalimentación por segmento se muestra junto a su segmento.

## Risks / Trade-offs

- **Formato exacto de `queryScheduledWorkoutDetails`** → el parser tolera texto y JSON
  ausente; si cambia, cae en laps medidos sin romper el sync.
- **Correspondencia fase-lap imperfecta** → tolerancias conservadoras, uno a uno y
  laps sobrantes visibles; nunca se inventa una fase.
- **Dobles sesiones del mismo deporte** → se prefiere no usar el plan antes que elegir
  mal; se muestran laps medidos.
- **Notas por índice** → si el workout cambia, las claves `phase:<n>` pueden apuntar a
  otra fase; se documenta y se mantiene la nota por posición.
- **Reparseo masivo** → solo se relee S3 cuando la versión es anterior; no consume la
  cuota de FIT de COROS.
- **Gym cardio sin distancia** → la UI y el prompt muestran solo FC y lo declaran; no
  se estiman ritmo ni distancia.
- **Migración** → `series` es nullable y el despliegue puede convivir con filas sin
  serie; el backfill las completa.

## Migration Plan

1. Migración `0021_session_detail_series` con `activity_fit_metrics.series` (JSON
   nullable). Depende de `0020_unique_indexes`.
2. Parser v2, sync/backfill con reparseo por versión y tests de FC.
3. Importación de workouts sueltos y tests del data source.
4. Módulo de detalle, endpoint y validación de retroalimentación.
5. Prompt y UI.
6. Reparsear las actividades existentes con el backfill y verificar la sesión del
   30-nov.
7. Rollback: quitar la UI y el endpoint; la columna `series` puede quedar sin uso. No
   se escriben datos en COROS, así que no hay rollback remoto.

## Open Questions

Ninguna bloqueante. El formato exacto del texto de `queryScheduledWorkoutDetails` se
confirma con una llamada de sonda durante la implementación; el diseño ya contempla la
ausencia de JSON.
