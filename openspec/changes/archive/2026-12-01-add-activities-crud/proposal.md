# Proposal

## Why

El listado interno de actividades es de solo lectura. El usuario necesita corregir
datos de actividades migradas y ocultar las que no corresponden, sin que la próxima
sincronización con COROS las reviva o sobrescriba.

## What Changes

- Agregar `GET /activities/{id}`, `PATCH /activities/{id}` y
  `DELETE /activities/{id}`.
- Marcar una actividad editada con `manual_override` para que la sincronización no
  sobrescriba sus campos.
- Implementar borrado lógico con `deleted_at`: la actividad desaparece de la lista,
  pero la sincronización conserva la marca y no la revive.
- Excluir las actividades eliminadas del listado y de la consulta individual.
- Agregar acciones de editar y eliminar en `/activities`, con formulario y
  confirmación.
- **No** incluye alta manual de actividades externas; eso queda para un cambio
  posterior.
- Sin cambios en notas, IA, FIT ni en el dashboard.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `activities`: edición protegida, borrado lógico y consulta individual.
- `web-activities`: acciones de gestión en el listado interno.

## Impact

- Migración con `manual_override` y `deleted_at` en `activities`.
- Cambios en `ActivityRepository`, `ActivityRead` y el router de actividades.
- La sincronización de COROS respeta ediciones y eliminaciones.
- Cambios en `/activities` y en el cliente tipado.
- Tests de repositorio, router y Playwright.
- Documentación en `docs/activities.md` y actualizaciones de README y `docs/web.md`.
