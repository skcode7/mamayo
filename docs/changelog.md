# Changelog de COROS MCP

Vigilancia del changelog oficial del MCP de COROS. El watcher detecta cambios,
guarda evidencia y crea eventos para revisión humana. **No aplica cambios** al
adaptador, a las herramientas ni a la configuración de COROS.

## Fuentes

| Nombre | Tipo | URL | Estado inicial |
|---|---|---|---|
| `coros-mcp-changelog` | `changelog` | `https://raw.githubusercontent.com/coroslab/COROS-MCP/main/changelog/CHANGELOG.md` | Habilitada |
| `coros-mcp-stories` | `editorial` | `https://coros.com/stories/coros-metrics/mcp-testing` | Deshabilitada |

La fuente primaria es el Markdown del repositorio oficial. La página editorial es
opcional porque puede ser dinámica o no estructurada; se habilita editando
`source_watch.enabled` si se quiere vigilar.

## Detección

En cada ejecución:

1. Se consultan solo las fuentes habilitadas.
2. Se envían `If-None-Match` y `If-Modified-Since` si hay ETag o Last-Modified.
3. Un `304 Not Modified` actualiza la fecha de revisión y no crea eventos.
4. El contenido se normaliza (saltos de línea `\r\n`/`\r` → `\n`) y se calcula
   SHA-256.
5. Si el hash no cambió, se actualiza `last_checked_at` y no se crea evento.
6. Si cambió, se guarda el snapshot, se actualiza `last_changed_at` y se crea un
   evento con hash anterior, hash nuevo y un diff unificado limitado a 80 líneas.
7. La primera captura de una fuente también crea un evento, marcado como
   “Primera captura del changelog”.

Un error de red, timeout o HTTP ≥ 400 se registra en `last_error` sin borrar el
snapshot ni los eventos anteriores, y el chequeo continúa con la siguiente fuente.

## Límites de red

- Timeout: 20 segundos por fuente.
- User-Agent: `mamayo-changelog-watcher/0.1`.
- Frecuencia recomendada: una vez al día.
- No se scrapean páginas sin ETag ni se hacen reintentos agresivos.

## Endpoints

```bash
# Ejecuta el chequeo y devuelve el resumen por fuente
curl -X POST "http://localhost:8000/integrations/coros/changelog/check"

# Eventos detectados, más recientes primero
curl "http://localhost:8000/integrations/coros/changelog/events?limit=20"

# Estado de cada fuente
curl "http://localhost:8000/integrations/coros/changelog/status"
```

El resumen del chequeo incluye `total`, `checked`, `changed`, `unchanged`,
`not_modified`, `errors` y el estado de cada fuente (`changed`, `unchanged`,
`not_modified` o `error`).

Los eventos exponen fuente, fecha, hashes y resumen del diff. El contenido completo
queda en `source_watch.content_snapshot` y no se devuelve por la API.

## Ejecución programada

El mismo servicio se ejecuta sin pasar por HTTP:

```bash
# Local, dentro del contenedor de la API
docker compose exec api python scripts/check_changelog.py

# Solo una fuente
docker compose exec api python scripts/check_changelog.py --source coros-mcp-changelog
```

El script imprime el resumen en JSON y devuelve código de salida `1` si alguna
fuente falló. En producción, programarlo como tarea diaria de Coolify en el
contenedor de la API:

```bash
python scripts/check_changelog.py
```

No hay worker nuevo ni notificaciones push en esta etapa: los eventos quedan
consultables desde la API y el panel. La notificación (Web Push o email) queda para
un cambio posterior.

## Migración y rollback

La migración `0006_changelog_watch` crea `source_watch` y `changelog_events`, y
siembra las dos fuentes. El rollback elimina ambas tablas; no afecta actividades,
salud, planes ni la conexión con COROS.
