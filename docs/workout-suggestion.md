# Sugerencia de workout

Propone una sesión para el día siguiente cuando no hay una planificada. Usa el modelo
default de `workout_generation`, el perfil, las preferencias, la carga de 7 y 14 días y
el calendario. La aprobación crea una **sesión local**; no escribe en COROS.

## Flujo

1. Inicio detecta que no hay sesión para mañana.
2. El usuario pulsa **Generar sugerencia**.
3. La API construye el contexto, llama al modelo y guarda la propuesta como `pending`.
4. El usuario puede **Aprobar**, **Descartar** o **Regenerar**.
5. Aprobar crea la sesión en `scheduled_workouts` con `origin = "app"` y la muestra como
   próximo workout.

## Estados

| Estado | Uso |
|---|---|
| `pending` | Propuesta vigente, se puede aprobar o descartar |
| `approved` | Aprobada; tiene una sesión local vinculada |
| `dismissed` | Descartada por el usuario |
| `failed` | El modelo falló o devolvió JSON inválido |
| `superseded` | Reemplazada por una generación más reciente |

Solo puede haber una `pending` por fecha: al regenerar, la anterior pasa a `superseded`.

## Sesión local

Al aprobar se crea una fila en `scheduled_workouts`:

- `origin = "app"`.
- `external_key = "suggestion:<id>"`, estable e idempotente.
- Fecha objetivo, título, deporte, duración y estado `Planned`.
- `structure = {"source": "suggestion", "phases": [...]}`.

La estructura no tiene `sections`, así que la correspondencia actividad↔workout la
ignora. El sync de COROS nunca borra ni sobrescribe filas `origin = "app"`; la fase 3 las
usará para crear el workout en COROS.

## Endpoints

```http
POST /workouts/suggestions
GET  /workouts/suggestions?date=YYYY-MM-DD
POST /workouts/suggestions/{id}/approve
POST /workouts/suggestions/{id}/dismiss
```

```bash
curl -X POST "http://localhost:8000/workouts/suggestions"
curl "http://localhost:8000/workouts/suggestions"
curl -X POST "http://localhost:8000/workouts/suggestions/1/approve"
```

`POST /workouts/suggestions` responde:

- `409` si ya hay una sesión planificada para la fecha.
- `503` si falta el modelo de `workout_generation` o la clave del proveedor.
- `502` si el proveedor falla o devuelve una respuesta inválida.

## Contrato de la propuesta

El modelo responde solo JSON con deporte, título, duración, intensidad, resumen,
justificación y fases. Cada fase tiene tipo (`warmup`, `work`, `recovery`, `cooldown`,
`block`), objetivo, distancia o duración, intensidad y notas opcionales. La fuerza no
puede incluir distancias, ejercicios, series ni pesos: solo bloques y duración.

## Límites

- No escribe en COROS.
- No genera en segundo plano ni envía notificaciones.
- No inventa datos de salud ni diagnósticos.
- La creación real en COROS queda para la fase 3.
