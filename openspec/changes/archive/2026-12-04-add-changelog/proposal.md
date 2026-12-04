# Proposal

## Why

El proyecto ya tiene 23 changes archivados y ninguna superficie que resuma qué cambió
y desde cuándo. El historial vive disperso entre `openspec/changes/archive/`, los
commits y `docs/`, así que reconstruir la evolución de la plataforma exige leer
decenas de archivos. Además, el único archivo llamado `changelog` del repo
(`docs/changelog.md`) documenta el watcher del MCP de COROS, no el producto, lo que
genera confusión.

## What Changes

- Agregar `CHANGELOG.md` en la raíz como fuente única del historial del producto,
  con formato Keep a Changelog en español y versionado SemVer `0.x`.
- Reconstruir el historial de los 23 changes archivados en cinco versiones agrupadas
  por tema (0.1.0 a 0.5.0) y registrar este cambio como 0.6.0.
- Agregar un script Node sin dependencias que convierte el Markdown en un JSON
  estable, versionado dentro de `apps/web`, con modo de verificación de frescura.
- Agregar la ruta `/novedades` en la PWA con el historial completo y una entrada
  **Novedades** en el menú de usuario, en negrita y con indicador de versión no leída.
- Renombrar `docs/changelog.md` a `docs/coros-changelog-watch.md` y actualizar sus
  referencias, para separar el watcher de COROS del historial del producto.
- Documentar la convención de mantenimiento: al archivar un change se agrega su
  entrada y se regenera el JSON.

## Capabilities

### New Capabilities

- `changelog`: define el historial versionado del producto como fuente única en
  Markdown, su estructura, el esquema de versiones, la generación determinista del
  JSON que consume la PWA y la validación de frescura y trazabilidad.
- `web-changelog`: define la vista `/novedades` en la PWA, su acceso desde el menú de
  usuario y el indicador de versión no leída, incluido el comportamiento sin conexión.

### Modified Capabilities

- `web-dashboard`: el menú de usuario incorpora una entrada a Novedades con
  indicador de cambio, además de los atajos actuales.

## Impact

- `CHANGELOG.md` nuevo en la raíz del repositorio.
- `scripts/changelog-to-json.mjs` nuevo, sin dependencias externas.
- `apps/web/src/lib/changelog.generated.json` nuevo y versionado.
- `apps/web/package.json`: scripts `changelog:build` y `changelog:check`.
- `apps/web/src/routes/novedades/+page.svelte` nuevo.
- `apps/web/src/lib/components/UserMenu.svelte`: nueva entrada con indicador.
- `docs/changelog.md` → `docs/coros-changelog-watch.md`, con referencias en
  `README.md` y `docs/production.md`.
- `README.md`, `docs/web.md` y `AGENTS.md`: documentación y convención de
  mantenimiento.
- No modifica la API, la base de datos, las migraciones ni las dependencias del
  proyecto. El build de Docker no cambia porque el JSON generado se versiona.
