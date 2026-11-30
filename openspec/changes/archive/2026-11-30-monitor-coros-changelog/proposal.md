# Proposal

## Why

El MCP de COROS cambia con frecuencia: nuevas herramientas, límites y formatos. Sin un watcher, esos cambios pasan desapercibidos y la integración se queda atrás. Detectar el changelog permite evaluar y aprovechar nuevas capacidades a tiempo.

## What Changes

- Vigilar el changelog oficial del MCP y, opcionalmente, la página editorial de COROS.
- Guardar snapshots y hashes para detectar cambios sin duplicar eventos.
- Crear un evento cuando el contenido cambia, con un resumen del diff.
- Exponer el estado del watcher y los eventos detectados.
- Permitir una ejecución manual y otra programada por cron/Coolify.
- No se aplican cambios automáticamente a la integración.

## Capabilities

### New Capabilities

- `integrations/coros-changelog`: vigilancia de fuentes, snapshots y eventos de cambio del MCP.

### Modified Capabilities

Ninguna.

## Impact

- Nuevas tablas: `source_watch` y `changelog_events`.
- Nuevos endpoints: `POST /integrations/coros/changelog/check`, `GET /integrations/coros/changelog/events` y `GET /integrations/coros/changelog/status`.
- Nuevo módulo `app/changelog/` con fetcher, hasher, diff y servicio.
- Sin dependencias nuevas; se usa httpx.
- No hay cambios en actividades, salud ni planes.
- La notificación push queda para un cambio posterior.
