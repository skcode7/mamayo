# Tasks

## 1. Cliente y componente

- [x] 1.1 Agregar `syncActivities(days, includeFit)` y el tipo `SyncResult` al cliente; verificar que `pnpm check` acepta el tipo y que la petición usa `POST /integrations/coros/sync?days=7&include_fit=true`.
- [x] 1.2 Crear `SyncButton.svelte` con estados “Sincronizar”/“Sincronizando…”, bloqueo mientras corre, aviso sin conexión, foco visible y `aria-busy`; verificar que `pnpm check` compila el componente.

## 2. Integración en el listado

- [x] 2.1 Agregar el botón al encabezado de `/activities`, mostrar el resultado o error en un aviso separado y recargar la primera página al terminar; verificar con una sincronización real que aparecen actividades nuevas y que el listado vuelve a `offset=0`.
- [x] 2.2 Documentar el flujo, el alcance solo de actividades y los estados en `apps/web/README.md` y `docs/web.md`; verificar que el texto coincide con la interfaz.

## 3. Dashboard

- [x] 3.1 Quitar el botón de recarga del dashboard y hacer que pulsar el periodo activo ejecute `load()`; verificar que consulta `GET /dashboard/summary` y no envía ninguna petición de sync.
- [x] 3.2 Actualizar `docs/web.md` y `apps/web/README.md` para describir la recarga desde el periodo activo; verificar que no mencionan un botón “Recargar”.

## 4. Verificación final

- [x] 4.1 Ejecutar `pnpm check` y `pnpm build`; verificar que la PWA sigue sirviendo el shell, el manifest y el service worker.
- [x] 4.2 Revisar `/activities` en 360 px y escritorio: botón visible, foco por teclado, estado de carga, resultado, error sin conexión y listado conservado tras un fallo.
- [x] 4.3 Ejecutar `openspec validate add-activity-sync-button --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar `add-activity-sync-button` después de revisar el resultado en la PWA.
- Dejar la sincronización de salud y planes para un cambio posterior.
