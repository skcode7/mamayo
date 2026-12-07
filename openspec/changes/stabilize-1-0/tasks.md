# Tasks

## 1. P0 — actualización de la PWA

- [x] 1.1 Registrar el service worker con `updateViaCache: 'none'`, comprobar actualizaciones al abrir/volver a la app y detectar `controllerchange`/`registration.waiting`; implementar el banner **Nueva versión disponible** con **Actualizar** y verificar con `pnpm check`.
- [x] 1.2 Verificar el aviso con dos builds locales/preview y, si es posible, en la PWA instalada; comprobar que no aparece en la primera instalación y que no recarga solo mientras hay un formulario abierto.
- [x] 1.3 Eliminar `FloatingActions.svelte`, su uso en el dashboard y sus referencias en `docs/web.md`; verificar que `rg FloatingActions` no encuentre restos y que el dashboard se vea bien en 360 px y escritorio.
- [x] 1.4 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores y documentar en `docs/web.md` el aviso de actualización.

## 2. P1 — pendiente de las notas del usuario

- [ ] 2.1 Recibir las notas de P1, actualizar `proposal.md`, las specs y estas tareas con requisitos verificables; no implementar P1 hasta completar este paso.

## Workflow follow-up

- Desplegar P0 a producción y comprobar el aviso con un segundo deploy.
- Usar la app unos días y recoger la fricción real antes de detallar P1.
- Al cerrar P1, actualizar `CHANGELOG.md` y archivar el change.
