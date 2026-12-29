# Design

## Context

Ver `proposal.md - Why`. El adaptador de salud llama directamente a
`queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel` y
`queryRecoveryStatus`; el de actividades llama a `getActivityDetail`; y el perfil llama
a `queryFitnessAssessmentOverview`. El MCP vigente desde el 2026-12-17 consolidó esas
capacidades en `queryDailyHealthData`, `queryEvoLab`, `queryActivitySummary` y
`queryActivityDetail`.

La API ya degrada por herramienta: los errores en salud se agregan a `warnings` y no
abortan el scope; los errores de detalle de actividad también generan un aviso. El
modelo de datos (`health_daily`, `coros_raw_payload`, `activities.coros_detail`) y el
contrato hacia la PWA no dependen del nombre de la herramienta MCP.

## Goals / Non-Goals

**Goals:**

- Volver a obtener salud, detalle de actividad y condición física con las herramientas
  vigentes del MCP de COROS.
- Mantener los campos normalizados y los contratos actuales de API, PWA y análisis.
- Conservar la respuesta cruda de cada herramienta nueva para trazabilidad.
- Cubrir con pruebas los formatos nuevos y la degradación parcial.

**Non-Goals:**

- Cambiar el esquema de base de datos, endpoints, PWA o prompts de análisis.
- Incorporar campos nuevos del MCP (peso, rutas, marcas personales, etapas de sueño).
- Corregir automáticamente el adaptador cuando COROS cambie herramientas en el futuro.
- Escribir datos en COROS.

## Decisions

### 1. Salud: consolidar la consulta diaria y recuperación en dos herramientas

`CorosHealthDataSource.fetch_health` conservará las ventanas de 7 días para las series
que lo exigen (`querySleepOverview`, `querySleepHrv`, `queryHealthCheckTimeSeries`,
`queryStressTimeSeries`). Para los indicadores diarios:

- `queryDailyHealthData` se invoca una vez para el rango solicitado con `{"days": days}`
  (equivalente a `metrics: "all"`). De su respuesta se extraen pasos, calorías,
  ejercicio, estrés, sueño y FC promedio/mínima/máxima y FC en reposo cuando estén
  presentes. Se conserva el payload crudo bajo `queryDailyHealthData`.
- `queryEvoLab` se invoca con `{"section": "recovery"}` y sin fechas para obtener el
  estado actual; se asocia a la fecha final de la sincronización como hoy. El payload
  crudo se guarda bajo `queryEvoLab`.

Si en la validación real `queryDailyHealthData` no devolviera alguno de los indicadores
en el modo por defecto, se hará una segunda consulta con
`metrics: "heartRate"` o `metrics: "stress"` usando el mismo rango, sin duplicar fechas
ni sobrescribir valores presentes. Si el rango excede el límite que acepte la
herramienta, se dividirá en ventanas con `startDate` y `endDate` y se consolidará por
fecha.

Alternativa descartada: mantener un método por métrica con nombres inventados o
imitando las herramientas retiradas. Solo generarían llamadas inválidas.

### 2. Actividades: usar `queryActivitySummary` como reemplazo del detalle

`CorosMCPDataSource.fetch_activity_detail` invocará `queryActivitySummary` con
`labelId` y `sportType`. Ese es el reemplazo documentado para el resumen de rendimiento
que contiene tiempos, distancia, FC, ritmo, cadencia y los campos de esfuerzo/carga que
ya consume Mamayo. Si la respuesta real ubica algún campo requerido únicamente en
`queryActivityDetail`, se consultará esa herramienta solo para ese caso y se combinará
el texto antes de parsearlo.

Se mantienen el nombre del método interno, la columna `activities.coros_detail`, el
formato `{parsed, raw, fetched_at}` y las claves normalizadas. El parser se ajusta a
las etiquetas reales de la nueva respuesta y deja en `null` los campos ausentes. El
texto crudo se conserva para trazabilidad y no se expone en endpoints.

Alternativa descartada: renombrar columnas o el contrato de `coros_detail`. El análisis
y el contexto de workouts ya consumen esas claves; no hay beneficio en migrarlas.

### 3. Perfil: reemplazar fitness por `queryEvoLab`

`CorosMCPDataSource.fetch_fitness_assessment` invocará `queryEvoLab` con
`{"section": "overview"}`. `parse_fitness_assessment` se mantiene como contrato de
salida (`vo2max`, `running_level`, `threshold_pace_seconds_per_km` y `predictions`) y
se ajusta al texto real si cambian las etiquetas. Los campos ausentes siguen siendo
nulos y no se inventan valores.

### 4. Validación con respuestas reales y pruebas

Antes de cerrar los parsers se registrará una respuesta real de cada herramienta
nueva, sin tokens ni datos personales innecesarios, para verificar el formato de
texto. Esas respuestas sirven de base para fixtures anónimos en
`test_health_parser.py`, `test_health_data_source.py`, `test_activity_detail.py`,
`test_coros_data_source.py` y `test_profile.py`.

Las pruebas de los data sources verificarán nombres de herramientas y argumentos
exactos, además de que ya no se llamen las herramientas retiradas. Las pruebas de
errores verificarán que una falla de `queryEvoLab` o `queryDailyHealthData` deja aviso
y conserva los demás datos.

### 5. Documentación y scripts

Se actualizan `docs/health.md`, `docs/fit-metrics.md`, `docs/profile.md`,
`docs/ai.md`, `docs/coros-mcp-validation.md` y `apps/api/README.md` para citar las
herramientas vigentes. `scripts/fetch_activity_details.py` sigue usando
`fetch_activity_detail` y queda operativo para completar los detalles pendientes tras
el despliegue.

## Risks / Trade-offs

- **El texto de las herramientas nuevas no coincide con lo esperado** → se valida contra
  una respuesta real antes de cerrar el parser, se conserva `raw` y se agregan fixtures
  con el formato observado.
- **Algún campo de `getActivityDetail` ya no existe en las nuevas herramientas** → el
  parser lo deja en `null`; el análisis y el contexto ya manejan campos ausentes sin
  inventar valores.
- **`queryDailyHealthData` limita el rango en modo diario** → si ocurre, se consulta por
  ventanas con `startDate`/`endDate` y se consolida por fecha.
- **Mayor latencia por una consulta extra de métricas** → solo se hará si la respuesta
  por defecto no trae los indicadores; se evita llamar por cada métrica.
- **Datos existentes de salud con nombre de herramienta anterior en
  `coros_raw_payload`** → se conservan tal cual; las filas nuevas usan los nombres
  vigentes. No hay migración necesaria.

## Migration Plan

1. Implementar y probar los adaptadores y parsers con fixtures reales.
2. Desplegar solo la API; la PWA no cambia.
3. Ejecutar una sincronización manual y verificar que desaparecen los avisos de
   `queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel`,
   `queryRecoveryStatus` y detalle de actividades.
4. Ejecutar el backfill de detalle (`scripts/fetch_activity_details.py --limit 10`) para
   completar las actividades pendientes.
5. Rollback: revertir el despliegue de la API. No hay migraciones ni cambios de datos
   irreversibles.
