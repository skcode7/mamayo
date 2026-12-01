# Notas de actividad

Notas de texto asociadas a una actividad migrada. Sirven como contexto para el
análisis con IA y para conservar sensaciones del entrenamiento.

## Endpoints

```http
GET    /activities/{id}/notes
POST   /activities/{id}/notes
PATCH  /activities/{id}/notes/{note_id}
DELETE /activities/{id}/notes/{note_id}
```

```bash
curl "http://localhost:8000/activities/1/notes"

curl -X POST "http://localhost:8000/activities/1/notes" \
  -H "Content-Type: application/json" \
  -d '{"content":"Me sentí fuerte en la última subida."}'
```

- El contenido es obligatorio, no puede ser solo espacios y tiene un máximo de 5000
  caracteres.
- Las notas se listan por creación ascendente.
- Una actividad eliminada responde `404`; sus notas no se exponen.
- Una nota que no pertenece a la actividad responde `404`.

## UI

En `/activities`, la acción de notas abre un diálogo con:

- Lista de notas existentes.
- Alta de una nota nueva.
- Edición y borrado con confirmación.

No hay audio ni transcripción en esta etapa. El texto se guarda en PostgreSQL; no se
sube ningún archivo.
