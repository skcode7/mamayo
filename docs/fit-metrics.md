# Métricas FIT y detalle de COROS

La API guarda un resumen agregado de cada actividad para enriquecer el análisis con
IA. No guarda ni envía la serie de registros por segundo.

## Fuentes

| Fuente | Uso |
|---|---|
| FIT (`session`, `lap`, `set`, `record`) | Métricas medidas: tiempos, distancia, FC, ritmo, desnivel, cadencia, zancada, potencia, temperatura, laps, sets y splits. |
| `queryActivitySummary` | Campos que no están en el FIT: esfuerzo percibido, carga, TE aeróbico/anaeróbico, foco y performance. |

Cuando ambos traen el mismo dato, manda el FIT. No se usa el “Moving Average Pace” de
COROS si el FIT ya trae ritmo.

## Tabla `activity_fit_metrics`

Un registro por actividad:

| Campo | Uso |
|---|---|
| `activity_id` | Actividad, único y en cascada |
| `status` | `parsed` o `failed` |
| `parser_version` | Versión del parser |
| `summary` | Resumen agregado |
| `laps` | Todos los laps del FIT |
| `sets` | Series de fuerza |
| `splits` | Splits agregados de running o ciclismo |
| `structure` | Solo bloques explícitos, por ejemplo `total_body` inicial/final |
| `error` | Error de parseo |
| `parsed_at` | Fecha del último parseo correcto |

No hay columnas para registros por segundo, coordenadas ni claves S3.

## Resumen

Incluye, cuando existen:

- Deporte y subdeporte.
- Distancia, tiempo en movimiento y tiempo total.
- Pausas: cantidad, segundos y pausa mayor.
- Ritmo o velocidad media y máxima.
- FC media, máxima y mínima.
- Cadencia y unidad (`spm` o `rpm`).
- Zancada y potencia.
- Desnivel positivo y negativo.
- Temperatura y calorías.
- Cantidad de registros usados para derivar métricas.
- Deriva de FC y percentiles de ritmo para running.
- Series de trabajo/descanso, repeticiones, volumen externo y bloques para fuerza.

## Laps

Se guardan todos los laps, sin recortes ni etiquetas de fase. No se asume que el lap
del medio sea el principal. Cada lap incluye distancia, duración, ritmo o velocidad,
FC media/máx, desnivel, cadencia, zancada, potencia, calorías y temperatura.

## Sets de fuerza

Cada mensaje `set` se guarda con:

- Tipo (`active` o `rest`).
- Categoría y subtipo.
- Nombre del ejercicio cuando el subtipo se puede decodificar.
- Repeticiones, peso y volumen (`peso × repeticiones`).
- Duración y descanso posterior.
- FC media/máx y calorías del lap.
- Bloque `inicio`, `fin` o `trabajo`.

Si falta el subtipo, el nombre específico queda nulo y no se inventa. Los bloques
`total_body` inicial/final se separan del trabajo y sus repeticiones no suman al
volumen.

## Splits

- Running: 1 km.
- Ciclismo: 5 km.
- Sin distancia: lista vacía.
- Máximo 50 filas; si hay más, se usa un paso mayor.
- Se calculan con tiempo en movimiento, no con el tiempo detenido.

## `queryActivitySummary`

El detalle de COROS se consulta durante el sync para actividades que todavía no lo
tienen. Si la respuesta nueva deja algún campo requerido únicamente en
`queryActivityDetail`, se completa con esa herramienta. Se guarda en
`activities.coros_detail`:

```json
{
  "parsed": {
    "perceived_effort": "Somewhat Tired",
    "training_load": 257,
    "aerobic_te": 4.1,
    "anaerobic_te": 2.8,
    "training_focus": "Base",
    "performance": "Normal"
  },
  "raw": "texto original",
  "fetched_at": "2026-12-02T..."
}
```

El texto crudo se conserva para trazabilidad y no se expone en endpoints. La consulta
está limitada a 10 actividades por sync para no disparar la latencia. Las actividades
restantes se completan con el backfill.

### Uso en el contexto de generación

El módulo `app/workout_context/` lee de `parsed` solo `training_load`, `aerobic_te`,
`anaerobic_te` y `perceived_effort`. Las reglas son:

- **Carga:** se suma solo lo que tiene dato. El total y la cantidad con dato viajan
  juntos, y las actividades sin carga se cuentan en `missing.training_load`.
- **TE aeróbico y anaeróbico:** no son sumables. Se reporta el promedio de los valores
  presentes, o `null` si no hay ninguno.
- **RPE:** es una etiqueta de texto (por ejemplo `Somewhat Tired`). Se devuelven
  conteos por etiqueta; no se convierte a una escala numérica.
- **Sin detalle:** una actividad sin `coros_detail` (por ejemplo, fuerza sin detalle)
  cuenta como actividad, pero no aporta carga ni TE. Nunca se estima con cero.

Ver [`docs/plans.md`](plans.md) para la estructura de sesiones planificadas y los
límites de COROS.

## Serie de FC por minuto

El parser agrega `series.heart_rate_minutes` a `activity_fit_metrics` con buckets por
minuto: `at`, `samples`, `avg`, `min` y `max`. No se guarda la serie por segundo. Sin
FC, la lista queda vacía.

Para gym cardio es el único detalle disponible: el FIT del 30-nov solo tiene FC (sin
distancia, cadencia ni sets). La UI y el prompt usan estos buckets y calculan las zonas
con la FC máxima del perfil.

`PARSER_VERSION` sube a 2. El sync y `scripts/parse_fit_metrics.py` reparsan una
actividad `parsed` cuando su `parser_version` es anterior: releen el FIT de S3 y no
consumen cuota de COROS.

## Endpoint

```http
GET /activities/{id}/fit-metrics
```

Devuelve `summary`, `laps`, `sets`, `splits`, `structure`, `status`,
`parser_version` y `parsed_at`. Responde `404` si no hay métricas o el parseo falló.
No devuelve registros por segundo, GPS, payloads crudos ni claves S3.

## Sync y backfill

Al descargar un FIT, el sync lo parsea y guarda las métricas. Un error de parseo no
aborta la sincronización: queda un registro `failed` y un aviso. Si el FIT ya está en
S3 pero faltan las métricas o quedaron en `failed`, el sync relee el archivo y lo
reparsea antes de saltarlo. También lo relee cuando `parser_version` es anterior a la
versión actual.

Backfill manual:

```bash
cd apps/api

# Métricas FIT
uv run python scripts/parse_fit_metrics.py --limit 50

# Detalle de COROS
uv run python scripts/fetch_activity_details.py --limit 10

# Reparsear todo
uv run python scripts/parse_fit_metrics.py --force
uv run python scripts/fetch_activity_details.py --force
```

## Prompt

El prompt se arma en Markdown, con secciones y tablas. No usa JSON ni TOON.

- **Contexto de la sesión:** sesión, fecha local, intención declarada y
  retroalimentación del usuario.
- **Resumen:** distancia, tiempos, ritmo ajustado, mejor km, FC, cadencia media/máx,
  zancada, potencia, desnivel, subida principal, temperatura, calorías, pausas, RPE,
  carga y TE.
- **Calidad:** intervalos y recuperaciones caminando cuando las notas y los laps lo
  permiten.
- **Laps:** tabla completa con ritmo, FC, cadencia media/máx, potencia y desnivel.
- **Splits:** tabla de 1 km en running o 5 km en ciclismo.
- **Ejercicios:** tabla de fuerza con series, repeticiones, peso, volumen, descanso y
  FC.
- **Retroalimentación por ejercicio:** sección debajo de la tabla cuando existe.
- **Contexto histórico:** objetivo y progreso de la semana de la actividad, semana
  anterior, historial de 14 días y próxima sesión después de la actividad.
- **Contexto actual:** objetivo y progreso de la semana actual, historial de 7 días y
  próxima sesión desde hoy.

La lectura de la sesión usa el contexto histórico. La recomendación usa el contexto
actual. Si el calendario solo trae un código como `P10574`, el prompt lo muestra y
indica que no hay detalle de ejercicios.

La respuesta se pide en tres secciones: lectura de la sesión, qué cuidar y para la
próxima. No se envían registros por segundo, GPS, claves S3 ni IDs externos. Ver
[`docs/ai.md`](ai.md).
