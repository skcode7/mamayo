# Detalle de sesión

`GET /activities/{id}/session-detail` reúne en una respuesta el detalle útil de una
actividad para la pantalla de análisis. No escribe en COROS ni llama a un modelo de IA.

```http
GET /activities/{id}/session-detail
```

La respuesta incluye `activity_id`, `sport`, `source`, `segments` y `heart_rate`.

## Origen del detalle

`source` indica qué se está mostrando:

| Valor | Cuándo |
|---|---|
| `strength` | La actividad tiene sets de trabajo de fuerza. |
| `planned` | Hay un workout planificado compatible con fases. |
| `fit` | No hay plan compatible, pero hay laps medidos. |
| `none` | No hay ejercicios, fases, laps ni FC detallada. |

Para running, trail y ciclismo se busca un workout por la fecha local de la actividad
(zona horaria del perfil) y un deporte compatible. Solo se usa si hay **exactamente uno**
con estructura y secciones; si hay varios, se muestran los laps medidos. No se empareja
por nombre ni duración.

## Segmentos

Cada segmento tiene `key`, `kind`, `label`, `source`, `target`, `measured` y `feedback`.

- **Fuerza:** `kind=exercise`, clave `categoría:subtipo`, con series, repeticiones,
  tiempos, rango de peso, volumen, descanso y FC.
- **Fases planificadas:** `kind=phase`, clave `phase:<n>`. La etiqueta sale de
  `sectionType` y el objetivo:
  - Calentamiento, entrenamiento, recuperación o enfriamiento.
  - `7,00 km`, `10:00`, `120 m` o `Libre`.
  - Un grupo de intervalos se muestra como un segmento `8 × 400 m`.
- **Laps medidos:** `kind=lap`, clave `lap:<n>` y etiqueta `Lap N`, con distancia,
  tiempo, ritmo/velocidad y FC.

Las fases se emparejan con laps en orden y uno a uno:

- Distancia: tolerancia `max(10 % del objetivo, 200 m)`.
- Tiempo: tolerancia `max(10 % del objetivo, 60 s)`.
- Una fase sin coincidencia conserva su objetivo y `measured` nulo.
- Los laps sobrantes se agregan al final como laps medidos.

Nunca se etiqueta un lap como calentamiento o enfriamiento por su posición. Sin plan, se
muestran los laps medidos.

## Frecuencia cardíaca

`heart_rate` aparece cuando la actividad tiene la serie de FC por minuto:

- `summary`: muestras, promedio, mínimo, máximo, cantidad de minutos e inicio/fin.
- `zones`: segundos y porcentaje por zona, calculados con la FC máxima del perfil. Sin
  FC máxima, `zones` es nulo.
- `buckets`: promedio, mínimo, máximo y muestras de cada minuto. La web los muestra en
  la hora local del navegador.

Para gym cardio es el único detalle disponible: el FIT puede no tener distancia, ritmo,
cadencia ni sets. No se inventan esos valores.

## Retroalimentación

Cada segmento devuelve `feedback` si existe una entrada para su clave. Las claves
`phase:<n>` y `lap:<n>` se guardan en la misma tabla que la retroalimentación por
ejercicio y se escriben con
`PUT /activities/{id}/exercise-feedback/{key}`. Ver [`docs/activity-notes.md`](activity-notes.md).
