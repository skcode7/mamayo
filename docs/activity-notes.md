# Notas de actividad

Notas de texto asociadas a una actividad migrada. Sirven como contexto para el
análisis con IA y para conservar sensaciones del entrenamiento.

## Tipos de nota

| Tipo | Uso |
|---|---|
| `intention` | Lo que planeabas hacer antes de la sesión. Es el valor por defecto. |
| `feedback` | Cómo te sentiste, qué costó o qué ajustarías después de la sesión. |

Las notas creadas antes de este cambio quedan como `intention`. `POST` acepta
`intention` y `feedback`; cualquier otro tipo responde `422`.

## Endpoints

```http
GET    /activities/{id}/notes
POST   /activities/{id}/notes
PATCH  /activities/{id}/notes/{note_id}
DELETE /activities/{id}/notes/{note_id}
GET    /activities/{id}/exercises
GET    /activities/{id}/exercise-feedback
PUT    /activities/{id}/exercise-feedback/{exercise_key}
GET    /activities/{id}/session-detail
```

```bash
curl "http://localhost:8000/activities/1/notes"

curl -X POST "http://localhost:8000/activities/1/notes" \
  -H "Content-Type: application/json" \
  -d '{"content":"Me sentí fuerte en la última subida.","kind":"feedback"}'
```

- El contenido es obligatorio, no puede ser solo espacios y tiene un máximo de 5000
  caracteres.
- Las notas se listan por creación ascendente.
- Una actividad eliminada responde `404`; sus notas no se exponen.
- Una nota que no pertenece a la actividad responde `404`.

## Retroalimentación por ejercicio

`GET /activities/{id}/exercises` devuelve una fila por ejercicio de trabajo, agrupada
por `categoría:subtipo`. Incluye series, repeticiones, tiempos, rango de peso, volumen,
descanso promedio, FC media/máxima y la retroalimentación guardada.

`PUT /activities/{id}/exercise-feedback/{exercise_key}` crea o reemplaza el texto. La
clave debe existir en los sets de trabajo de la sesión; si no, responde `404`. Texto
vacío borra la entrada y responde `204`.

La clave es estable: `squat:squat`, `hip_stability:` cuando COROS no entrega subtipo.
Los sets de trabajo del mismo ejercicio se agrupan en una sola fila.

## Retroalimentación por segmento

El mismo endpoint acepta las claves del detalle de sesión:

- `phase:<n>` para una fase planificada.
- `lap:<n>` para un lap medido.

La clave debe existir en `GET /activities/{id}/session-detail`; si no, responde `404`.
El texto tiene un máximo de 2000 caracteres, el texto vacío borra la entrada y responde
`204`. Las notas de fases y laps se guardan en la misma tabla por actividad y clave, sin
mezclarse con `categoría:subtipo`. Si el workout planificado cambia, las claves
`phase:<n>` se remapean por posición. La retroalimentación general de la sesión se guarda
al perder el foco, igual que las notas por segmento.

## UI

En `/activities`, la acción de notas abre un diálogo con:

- Lista de notas con su tipo.
- Alta de una nota nueva, con selector de intención o retroalimentación.
- Edición y borrado con confirmación.

El diálogo de análisis incluye:

- Tabla de ejercicios con retroalimentación por fila.
- Campo de retroalimentación de la sesión.

No hay audio ni transcripción en esta etapa. El texto se guarda en PostgreSQL; no se
sube ningún archivo.
