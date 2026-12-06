# Proposal

## Why

Un error de configuración de S3 tumbó por completo la sincronización manual: la API
devolvió `500 Internal Server Error` antes de llamar a COROS y la UI lo presentó como
“No se pudo sincronizar con COROS”. El mensaje ocultó la causa real y una dependencia
opcional (FIT) impidió actualizar actividades, salud y planes. Hace falta separar los
errores de cada ámbito, degradar S3 sin abortar el sync y mostrar información
accionable.

## What Changes

- Clasificar los errores de sincronización con un código estable y un mensaje seguro
  y accionable, sin exponer stack traces, tokens ni detalles internos.
- Normalizar los endpoints S3 al cargar la configuración y validar que una
  configuración inválida no rompa el arranque ni la sincronización.
- Convertir una configuración o conexión S3 inválida en una advertencia: las
  actividades, la salud y los planes se sincronizan; solo se omite el FIT.
- Mantener el aislamiento por ámbito en `POST /sync/manual`: un fallo de un ámbito o de
  una dependencia no SHALL impedir los demás, y la respuesta SHALL indicar el estado y
  la causa de cada uno.
- Mostrar en el dashboard/menú de usuario y en `/activities` el error o la advertencia
  reales, distinguiendo entre fallo de COROS, fallo de S3/FIT y error inesperado.
- Cubrir con pruebas la configuración S3 inválida, el aislamiento entre ámbitos y los
  mensajes seguros, y documentar el comportamiento.

## Capabilities

### New Capabilities

<!-- Ninguna capability nueva. -->

### Modified Capabilities

- `integrations/coros-mcp`: errores de sincronización clasificados y seguros; la
  sincronización de actividades no aborta por fallos de FIT/S3.
- `activity-files`: una configuración S3 inválida o inaccesible deshabilita solo el FIT
  y deja una advertencia; nunca detiene la importación de actividades.
- `manual-sync`: el resultado por ámbito incluye un código y un mensaje accionable; un
  fallo de configuración o de un ámbito no impide ejecutar ni reportar los demás.
- `web-activities`: la sincronización muestra el mensaje real de la API y las
  advertencias, conserva el listado y no confunde un fallo de S3 con uno de COROS.
- `web-profile`: la sincronización del menú de usuario presenta el estado por ámbito,
  las advertencias y los errores accionables.

## Impact

- API: `config.py`, `storage/s3.py`, `sports/sync.py`, `sports/deps.py`,
  `sports/router.py`, `manual_sync/schemas.py`, `manual_sync/service.py` y routers de
  sincronización.
- Web: `lib/api/client.ts` y `schema.d.ts` si cambia el contrato, `routes/+page.svelte`,
  `routes/activities/+page.svelte` y `lib/components/SyncButton.svelte`.
- Tests: configuración, almacenamiento S3, servicio de sync, sync manual y routers.
- Documentación: `docs/activities.md`, `docs/web.md` y `docs/production.md`.
- Sin migraciones de base ni cambios en el modelo de datos.
