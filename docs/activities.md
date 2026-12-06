# Actividades

Listado y gestión de las actividades migradas desde COROS. El alta manual de
actividades externas todavía no está incluida.

## Endpoints

| Método | Ruta | Uso |
|---|---|---|
| GET | `/activities` | Listado paginado |
| GET | `/activities/{id}` | Detalle normalizado |
| PATCH | `/activities/{id}` | Editar datos normalizados |
| DELETE | `/activities/{id}` | Borrado lógico |
| GET | `/activities/{id}/fit` | URL firmada del FIT |

```bash
curl "http://localhost:8000/activities?limit=20&offset=0"
curl "http://localhost:8000/activities/1"
curl -X PATCH "http://localhost:8000/activities/1" \
  -H "Content-Type: application/json" \
  -d '{"sport_name":"Trote suave","location":"Parque","distance_meters":10000,"duration_seconds":3600}'
curl -X DELETE "http://localhost:8000/activities/1"
```

## Sincronización manual

Para la beta, el dashboard ofrece **Sincronizar**, que llama a `POST /sync/manual` y
actualiza actividades con FIT, salud y planes. La acción de `/activities` sigue
sincronizando solo actividades.

El próximo workout del dashboard y del análisis excluye sesiones `Completed`. Si la
sesión de hoy ya se hizo y el plan está sincronizado, se muestra la siguiente.

### Errores y advertencias

Los endpoints de sincronización usan estos códigos en la cabecera `X-Error-Code`:

| Código | HTTP | Significado |
|---|---|---|
| `coros_not_connected` | 409 | Hay que volver a conectar COROS |
| `coros_unavailable` | 502 | El MCP de COROS no respondió |
| `sync_failed` | 500 | Fallo inesperado durante la sincronización |
| `scope_failed` | — | Fallo inesperado de un ámbito en `/sync/manual` |

`/sync/manual` devuelve el resultado de cada ámbito con su `code` y mensaje seguro.
Un fallo de S3 o del FIT no es un error de sincronización: las actividades se guardan y
el resumen incluye una advertencia. La UI debe mostrar esa advertencia como tal, no
como un fallo de COROS.

## Edición

Campos editables: `sport_name`, `location`, `started_at`, `ended_at`,
`duration_seconds`, `distance_meters`, `avg_hr`, `calories` y `sets`.

- `external_id` y `sport_type` son inmutables; enviarlos responde `422`.
- Si cambian distancia y duración, se recalcula el ritmo.
- Una edición marca `manual_override=true`.
- La sincronización de COROS no sobrescribe una actividad con `manual_override`;
  conserva los valores editados.

El costo es que esa actividad deja de recibir cambios de COROS. Si se quiere volver
a la versión de COROS, hoy hay que hacerlo manualmente en la base.

## Borrado lógico

`DELETE /activities/{id}` marca `deleted_at` y responde `204`. La actividad:

- Deja de aparecer en `GET /activities` y en `GET /activities/{id}`.
- Su FIT responde `404`.
- No se revive en la próxima sincronización.
- Conserva la fila y el FIT en la base.

Una segunda eliminación responde `404`. No hay restauración desde la UI todavía.

## UI

En `/activities`, cada fila/card ofrece editar, eliminar, agregar notas y análisis con
IA. Editar abre un formulario con los campos permitidos; eliminar pide confirmación.
Después de guardar o eliminar se recarga la primera página del listado sin recargar el
navegador. Las notas y el análisis con IA ya están disponibles.

## Pendiente

- Alta manual/externa de actividades.
- Restauración de actividades eliminadas.
- Audio, transcripción e imágenes.

Las notas de texto y el análisis con IA ya están disponibles; ver
[`docs/activity-notes.md`](activity-notes.md) y [`docs/ai.md`](ai.md).
