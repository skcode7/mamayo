# Sincronización de planes y calendario

Importa la biblioteca de planes, las sesiones agendadas y el detalle de los planes
activos. Es una sincronización de **solo lectura**: no crea, modifica ni borra nada
en COROS.

## Herramientas

| Dato | Herramienta |
|---|---|
| Biblioteca de planes | `queryTrainingPlanLibrary` |
| Calendario | `queryTrainingSchedule` |
| Detalle de planes activos | `queryTrainingPlanDetails` |

## Ventanas

El calendario se consulta por el rango solicitado. El detalle de planes se consulta
en ventanas de hasta 28 días, porque la herramienta limita cada llamada. Los
resultados se consolidan por plan y sesión.

## Normalización

`training_plans` guarda el plan externo, nombre, estado, tipo, rol, semanas,
frecuencia, fechas, score y conteos de días, sesiones y descansos.

`scheduled_workouts` guarda cada sesión con fecha, nombre, plan, identificador de
sesión, deporte, estado, score y tiempo estimado. La clave estable es
`plan:{plan_id}:{id_in_plan}` o `standalone:{id_in_plan}`, no la fecha, para soportar
reprogramaciones sin duplicar.

El detalle de COROS puede traer deportes que el MCP no puede crear (por ejemplo,
fuerza). La API los guarda como datos de lectura; no intenta recrearlos.

## Estructura de sesiones

`scheduled_workouts.structure` guarda el `Course JSON` de `queryTrainingPlanDetails` tal
como llega, sin un esquema rígido de fases. Así no se pierden campos nuevos de COROS.

- **Running o ciclismo:** se conservan las fases o pasos que COROS exponga, con sus
  unidades originales.
- **Fuerza:** COROS solo entrega `sportType`. La estructura guarda ese dato y nada más.
  No se infieren ejercicios, series ni pesos.
- **Sin `Course JSON`:** la estructura queda nula.

Al re-sincronizar, una estructura recibida reemplaza a la anterior; una ausencia no
borra la que ya estaba guardada. `GET /training-schedule` expone el campo `structure`.

## Workouts sueltos y correspondencia

Además de los planes, el sync consulta `queryScheduledWorkoutDetails` para las sesiones
del calendario que no pertenecen a un plan (sin `Plan ID`) y tienen `idInPlan`. Guarda el
`Course JSON` completo en `structure` y su `sportType` en la sesión.

- Para guardar estructura detallada se aceptan los cursos que COROS describe con secciones:
  running (1), ciclismo (2) y trail (5). Esto no limita la comparación a nivel de sesión:
  los demás deportes se conservan con sus datos disponibles, sin inventar fases.
- Un deporte fuera de ese conjunto, o una respuesta sin `Course JSON`, deja la estructura
  nula sin borrar la sesión ni una estructura anterior.
- Los workouts de un plan siguen usando `queryTrainingPlanDetails`.

Para comparar una actividad ejecutada con su sesión, se usa la fecha local de la actividad
(zona horaria del perfil) y el deporte compatible:

| Plan | Actividad |
|---|---|
| 1 running | 100, 102–105 |
| 5 trail | 101 |
| 2 ciclismo | 200–209 (incluye Gravel) |
| 4 fuerza | 4, 402 |
| 400 gym cardio | 400, si COROS entrega ese código para la sesión |

Algunas sesiones también pueden llegar con el código de actividad en vez del código
canónico del plan; por ejemplo, `100` representa running. La API normaliza esos alias
para filtrar, comparar, asociar y mostrar el deporte, pero conserva sin cambios el
`Course JSON` original.

La asociación automática requiere una única sesión y una única actividad compatible ese
día; incluye sesiones locales de Mamayo y no requiere `Course JSON` ni fases. Si hay varias
opciones, no se elige al azar. Los deportes sin correspondencia conocida no se asocian
automáticamente.

El vínculo manual puede asociar una actividad compatible de otra fecha y prevalece sobre
la coincidencia automática. El vínculo identifica la sesión por su clave estable, así que
se conserva si COROS la reprograma. Al quitar manualmente una asociación, la sesión queda
excluida de nuevas coincidencias automáticas. La ausencia de actividad asociada no se
interpreta por sí sola como incumplimiento.

## Contexto para generación

El módulo `app/workout_context/` arma, sin llamar a ningún modelo, el contexto que usará
la generación de workouts. No tiene endpoint propio en esta fase. Incluye:

- **Perfil:** FC máxima, zonas, peso actual, threshold pace y preferencias de
  entrenamiento. Un valor ausente queda en `null` y aparece en `missing`.
- **Ventanas de 7 y 14 días:** sesiones por deporte, kilómetros de running, carga y TE
  (ver [`docs/fit-metrics.md`](fit-metrics.md)), RPE y días consecutivos de
  entrenamiento que terminan en el día de referencia.
- **Próximos 7 días:** sesiones ordenadas por fecha con su nivel de detalle, y la lista
  de días libres en `free_dates`. Un día libre no se rellena con un workout.
- **Actividad analizada:** cuando se pasa una actividad, su carga, TE, RPE y notas.

El nivel de detalle de cada sesión sigue la estructura guardada:

| `detail` | Significado |
|---|---|
| `structure` | Hay fases o pasos de COROS; se incluyen tal cual. |
| `sport_only` | Solo hay deporte y `sportType`. Se marca que no hay ejercicios, series ni pesos. |
| `missing` | No hay `Course JSON`. Se marca como sin estructura detallada. |

## Límites de COROS

- La fuerza no tiene detalle de ejercicios en el calendario. La generación debe pedir
  completar o registrar ese detalle en lugar de inventarlo.
- El MCP no mueve ni elimina sesiones. La escritura de workouts queda para fases
  posteriores y requiere aprobación explícita.
- El detalle de actividades (carga, TE y RPE) llega de forma parcial mientras se
  completa el backfill; las ventanas lo indican en `missing`.

## Endpoints

```bash
curl -X POST "http://localhost:8000/integrations/coros/sync/plans?from=2026-11-23&to=2026-12-20"
curl "http://localhost:8000/training-plans?limit=20"
curl "http://localhost:8000/training-schedule?from=2026-11-23&to=2026-12-20"
curl -X PUT "http://localhost:8000/training-schedule/42/activity" \
  -H "Content-Type: application/json" \
  -d '{"activity_id":123}'
curl -X DELETE "http://localhost:8000/training-schedule/42/activity"
```

El rango de sincronización debe ser válido y no superar 90 días. Una segunda
sincronización actualiza sin duplicar.

`PUT /training-schedule/{scheduled_workout_id}/activity` crea o reemplaza el vínculo
manual de esa sesión. La actividad debe existir, estar activa y tener un deporte
compatible; no es necesario que coincida la fecha. Una actividad que solo tenía una
coincidencia automática puede vincularse manualmente a otra sesión: desde entonces la
asociación manual prevalece y esa actividad deja de participar en otras coincidencias.
Si ya tiene un vínculo manual con otra sesión, la API responde `409` sin cambiarlo.
Una sesión inexistente o actividad inexistente responde `404`; un deporte incompatible
responde `422`.

`DELETE /training-schedule/{scheduled_workout_id}/activity` quita solo el vínculo de
esa sesión y la excluye de la asociación automática inmediata. Conserva la actividad y
la sesión planificada. Ambas operaciones devuelven la sesión actualizada con su
comparación; una sesión sin actividad queda como `pending`, no como incumplida.

## Privacidad e IDs

Los IDs internos de plan y sesión se usan solo como claves; no se muestran como
contenido principal en la API. Las respuestas excluyen payloads crudos y detalles
internos.

## Sesiones locales

Las sugerencias aprobadas crean sesiones en `scheduled_workouts` con `origin = "app"`.
Se distinguen de las de COROS y el sync no las borra ni las duplica. La fase 3 las usará
para crear el workout en COROS. Ver [`docs/workout-suggestion.md`](workout-suggestion.md).
