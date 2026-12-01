# Tasks

## 1. Modelo y migración

- [x] 1.1 Agregar `manual_override` y `deleted_at` al modelo `Activity` y crear la migración; verificar `upgrade head` y `downgrade base` en una base temporal.

## 2. Repositorio y sincronización

- [x] 2.1 Implementar la consulta individual activa, la edición con `manual_override` y el borrado lógico; verificar con tests que el listado y el detalle excluyan eliminadas.
- [x] 2.2 Ajustar la sincronización para preservar actividades editadas o eliminadas; verificar con tests que no sobrescriba ni reviva.

## 3. API

- [x] 3.1 Agregar los schemas de edición y los endpoints `GET`, `PATCH` y `DELETE /activities/{id}`; verificar detalle, edición, borrado, `404`, `422` y campos inmutables.
- [x] 3.2 Verificar que el endpoint del FIT responda `404` para una actividad eliminada.

## 4. Web

- [x] 4.1 Regenerar el schema de OpenAPI y agregar las funciones de cliente para editar y eliminar; verificar `pnpm check`.
- [x] 4.2 Agregar las acciones de editar y eliminar en la tabla y en las cards móviles, con nombres accesibles.
- [x] 4.3 Implementar el formulario de edición con validación, envío de campos permitidos y recarga del listado; verificar que los valores se actualicen sin recargar el navegador.
- [x] 4.4 Implementar la confirmación de eliminación y verificar que cancelar no envíe peticiones y que confirmar elimine la fila.

## 5. Documentación y verificación final

- [x] 5.1 Crear `docs/activities.md` y actualizar `docs/web.md`, `README.md` y `apps/api/README.md`; verificar que los endpoints y comandos documentados existan.
- [x] 5.2 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 5.3 Ejecutar `pnpm check`, `pnpm build` y las verificaciones de Playwright de edición y eliminación; verificar que todas pasen.
- [x] 5.4 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker.
- [x] 5.5 Ejecutar `openspec validate add-activities-crud --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio después de revisar la edición y eliminación en el navegador.
- El alta manual/externa y la restauración de eliminadas quedan para cambios posteriores.
