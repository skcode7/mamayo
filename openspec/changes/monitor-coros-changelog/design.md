# Design

## Context

El MCP de COROS publica un changelog en el repositorio oficial y una página editorial en `coros.com`. La página editorial puede ser dinámica o no estructurada; el changelog Markdown de GitHub es la fuente primaria confiable. Ver `proposal.md` y la delta spec.

## Goals / Non-Goals

**Goals:**

- Detectar cambios de forma barata y repetible.
- Conservar evidencia y un resumen para revisión humana.
- Ejecutarse manualmente y desde cron/Coolify.

**Non-Goals:**

- Aplicar cambios al adaptador automáticamente.
- Enviar notificaciones push en esta etapa.
- Scrapear páginas sin permisos ni respetar rate limits.
- Interpretar semánticamente cada cambio.

## Decisions

### Fuente primaria y secundaria

Primaria: `https://raw.githubusercontent.com/coroslab/COROS-MCP/main/changelog/CHANGELOG.md`.
Secundaria opcional: `https://coros.com/stories/coros-metrics/mcp-testing`, marcada como editorial y deshabilitada por defecto si genera ruido. La configuración vive en la tabla `source_watch`, no en código.

### Snapshot y eventos

`source_watch` guarda URL, `etag`, `last_modified`, `content_hash`, `last_checked_at`, `last_changed_at`, `last_error` y `enabled`. `changelog_events` guarda `watch_id`, `previous_hash`, `new_hash`, `summary`, `created_at`. Solo se crea un evento cuando el hash cambia.

### Hash y diff

Se calcula SHA-256 del contenido normalizado (saltos de línea unificados). El resumen usa `difflib.unified_diff` limitado a las primeras 80 líneas para evitar payloads gigantes. El contenido completo se guarda en el snapshot si se necesita auditar.

### HTTP condicional

Se envían `If-None-Match` y `If-Modified-Since` cuando existen. Un `304` no descarga ni crea evento. Timeout de 20 segundos, user-agent `mamayo-changelog-watcher/0.1`, y errores registrados por fuente.

### Ejecución

`POST /integrations/coros/changelog/check` ejecuta el chequeo y devuelve un resumen. Un script `scripts/check_changelog.py` permite invocarlo desde cron o una tarea de Coolify. No se crea un worker nuevo en este cambio; Procrastinate puede reemplazar el cron más adelante.

### Endpoints

- `POST /integrations/coros/changelog/check`.
- `GET /integrations/coros/changelog/events?limit=&offset=`.
- `GET /integrations/coros/changelog/status`.

## Risks / Trade-offs

- **Página editorial cambiante o no estructurada** → fuente secundaria opcional y deshabilitada por defecto.
- **Rate limits de GitHub** → ETag/Last-Modified y una ejecución diaria.
- **Ruido por cambios de formato** → normalización de saltos de línea y revisión humana.
- **Snapshot grande** → limitar el resumen y conservar el contenido solo si se requiere.
- **Sin notificaciones** → los eventos quedan consultables; Web Push llega después.

## Migration Plan

1. Crear `source_watch` y `changelog_events`.
2. Sembrar la fuente primaria y, si se quiere, la secundaria.
3. Programar el script diario en Coolify o cron.
4. Rollback: eliminar las tablas; no afecta la integración.

## Open Questions

- Canal de notificación preferido para los cambios (Web Push, email o solo panel).
- Si la página editorial debe habilitarse por defecto.
