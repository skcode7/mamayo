# Proposal

## Why

El botón “Actualizar” del dashboard solo vuelve a consultar los datos locales; no
pide actividades nuevas a COROS. Por eso una actividad recién registrada en el reloj
no aparece aunque el usuario pulse el botón. La lista `/activities` tampoco ofrece una
acción para sincronizar.

## What Changes

- Agregar una acción **Sincronizar** en el encabezado de `/activities` que ejecute
  `POST /integrations/coros/sync?days=7&include_fit=true`.
- Mostrar estado de carga, resultado (`found`, `created`, `updated`, FIT descargados y
  avisos) y errores de la API sin perder el listado actual.
- Al terminar con éxito, reiniciar la paginación y recargar la primera página.
- Deshabilitar la acción mientras hay una sincronización en curso para evitar
  solicitudes duplicadas.
- Quitar el botón de recarga del dashboard; pulsar el periodo activo vuelve a
  consultar el resumen local sin sincronizar con COROS.
- Mantener la acción operable por teclado y sin desbordes en 360 px.
- No sincronizar salud ni planes desde este botón y no agregar sincronización en
  segundo plano.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `web-activities`: agrega la sincronización manual de actividades desde el listado,
  con estados de carga, resultado y error.
- `web-dashboard`: quita el botón de recarga y permite recargar el resumen pulsando
  el periodo activo, sin sincronizar con COROS.

## Impact

- `apps/web/src/lib/api/client.ts`: función tipada para el endpoint de sync.
- `apps/web/src/lib/components/`: componente reutilizable de sincronización.
- `apps/web/src/routes/activities/+page.svelte`: acción en el encabezado, estado y
  recarga del listado.
- `apps/web/src/routes/+page.svelte`: periodo activo como acción de recarga.
- `apps/web/README.md` y `docs/web.md`: flujo de sincronización manual.
- Sin cambios en la API, la base de datos, dependencias ni variables de entorno.
