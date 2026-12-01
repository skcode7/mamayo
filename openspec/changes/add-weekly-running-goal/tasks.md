# Tasks

## 1. Modelo y migración

- [ ] 1.1 Crear el modelo `WeeklyRunningGoal` con `effective_from` único y la migración de Alembic; verificar `upgrade head` y `downgrade base` en una base temporal.

## 2. Servicio y API

- [ ] 2.1 Implementar el repositorio de objetivos con objetivo vigente y upsert por semana; verificar con tests el historial y la actualización en la misma semana.
- [ ] 2.2 Implementar el cálculo lunes–domingo de running para la semana actual y la anterior; verificar límites, solo códigos 100–105 y semanas sin actividades.
- [ ] 2.3 Implementar `GET` y `PUT /goals/weekly-running` con validación de metros; verificar creación, actualización, `422` y respuesta sin objetivo.
- [ ] 2.4 Agregar `weekly_goal` a `GET /dashboard/summary` reutilizando el servicio de objetivos; verificar con y sin objetivo.

## 3. Web

- [ ] 3.1 Regenerar el schema de OpenAPI, agregar el cliente para objetivos y los tipos necesarios; verificar `pnpm check`.
- [ ] 3.2 Implementar el widget sobre las tarjetas con objetivo, acumulado, porcentaje, barra de progreso y resultado de la semana anterior; verificar con datos reales y sin objetivo.
- [ ] 3.3 Implementar el formulario modal para definir/editar el objetivo en kilómetros, con validación y actualización sin recargar; verificar envío en metros y error para valores inválidos.
- [ ] 3.4 Verificar el widget y el formulario a 360 px y en escritorio, con foco visible y teclado.

## 4. Documentación y verificación final

- [ ] 4.1 Crear `docs/goals.md` y actualizar `docs/dashboard.md`, `docs/web.md`, `apps/web/README.md` y el README principal; verificar que los comandos y endpoints documentados existan.
- [ ] 4.2 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 4.3 Ejecutar `pnpm check` y `pnpm build`, y las verificaciones de Playwright del widget, formulario y mobile-first.
- [ ] 4.4 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker.
- [ ] 4.5 Ejecutar `openspec validate add-weekly-running-goal --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio después de revisar el objetivo en el home.
- El perfil, el historial visible de objetivos y el borrado del objetivo quedan para cambios posteriores.
