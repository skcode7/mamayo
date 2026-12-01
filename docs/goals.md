# Objetivo semanal de running

Permite definir cuántos kilómetros de running se quieren acumular por semana y ver el
progreso de la semana actual y el resultado de la anterior.

El objetivo es independiente del perfil. Todavía no existe un módulo de perfil; cuando
se agregue, podrá aportar zona horaria y preferencias.

## Endpoints

```http
GET /goals/weekly-running
PUT /goals/weekly-running
```

```bash
curl "http://localhost:8000/goals/weekly-running"

curl -X PUT "http://localhost:8000/goals/weekly-running" \
  -H "Content-Type: application/json" \
  -d '{"target_distance_meters":40000}'
```

`target_distance_meters` debe ser mayor que cero y menor o igual a 1.000.000. Un
valor inválido responde `422`.

## Respuesta

```json
{
  "target_distance_meters": 40000,
  "current_week": {
    "from": "2026-11-30",
    "to": "2026-12-06",
    "distance_meters": 28000
  },
  "previous_week": {
    "from": "2026-11-23",
    "to": "2026-11-29",
    "distance_meters": 19200
  },
  "updated_at": "2026-12-01T12:00:00Z"
}
```

Sin objetivo definido, `target_distance_meters` y `updated_at` son `null`; las dos
semanas se devuelven igualmente.

## Semanas

- La semana empieza el lunes y termina el domingo.
- Los límites se calculan en UTC, igual que `Activity.started_at`.
- Solo se suman actividades de running: códigos 100–105.
- La semana anterior es la semana inmediatamente previa.
- Cambiar el objetivo en la misma semana actualiza la fila vigente; en una semana
  nueva se conserva el historial.

La zona horaria local queda pendiente hasta que exista perfil. Un entrenamiento muy
cerca de la medianoche puede quedar en la semana UTC adyacente.

## Uso en el dashboard

`GET /dashboard/summary` incluye el mismo objeto en `weekly_goal`. El home muestra el
widget sobre las tarjetas con acumulado, objetivo, porcentaje, barra de progreso y
resultado de la semana anterior. El formulario envía kilómetros y la web los convierte
a metros.
