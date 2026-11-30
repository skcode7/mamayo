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

## Endpoints

```bash
curl -X POST "http://localhost:8000/integrations/coros/sync/plans?from=2026-11-23&to=2026-12-20"
curl "http://localhost:8000/training-plans?limit=20"
curl "http://localhost:8000/training-schedule?from=2026-11-23&to=2026-12-20"
```

El rango de sincronización debe ser válido y no superar 90 días. Una segunda
sincronización actualiza sin duplicar.

## Privacidad e IDs

Los IDs internos de plan y sesión se usan solo como claves; no se muestran como
contenido principal en la API. Las respuestas excluyen payloads crudos y detalles
internos.
