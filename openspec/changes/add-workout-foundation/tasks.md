# Tasks

## 1. Modelo y migración

- [ ] 1.1 Crear migración `0018` con `user_profile.training_preferences` y `scheduled_workouts.structure`; verificar upgrade y downgrade en base temporal.
- [ ] 1.2 Agregar `training_preferences` a `ProfileRead`, `ProfileUpdate` y al repositorio; verificar guardado, lectura, días únicos, duración 1–300 y notas máximas.
- [ ] 1.3 Extender `PlanCourse` y `apply_course` para guardar el `Course JSON` en `structure`; verificar running con fases, fuerza con solo `sportType` y estructura nula.

## 2. IA y ajustes

- [ ] 2.1 Agregar `workout_generation` a `use_types` y `DELETE /ai/models/{id}`; verificar borrado, `404`, default eliminado y que no se expongan secretos.
- [ ] 2.2 Crear `/settings/ai` con listado por `use_type`, formulario de creación/edición, enable, default, reasoning low/medium, prompt append y eliminación confirmada; verificar 360 px y escritorio.
- [ ] 2.3 Agregar **Ajustes de IA** al menú de usuario; verificar navegación, cierre del menú y foco por teclado.
- [ ] 2.4 Regenerar el schema web y agregar funciones tipadas de modelos; verificar `pnpm check`.

## 3. Preferencias de perfil

- [ ] 3.1 Agregar la tarjeta **Preferencias de entrenamiento** en `/profile`: días, duración máxima, equipo, deportes y notas; guardar con `PATCH /profile`.
- [ ] 3.2 Verificar preferencias vacías, guardado, recarga, validación y 360 px/escritorio sin desbordes.
- [ ] 3.3 Documentar las preferencias en `docs/profile.md` y verificar que el texto aclara que no son diagnóstico médico.

## 4. Contexto de generación

- [ ] 4.1 Crear el módulo `workout_context` con perfil, ventanas de 7/14 días, carga/TE/RPE, días consecutivos y próximos 7 días con huecos.
- [ ] 4.2 Verificar carga completa, carga parcial, sin actividades, fuerza sin detalle, running con estructura y calendario vacío.
- [ ] 4.3 Documentar el contexto y los límites de COROS en `docs/plans.md` y `docs/fit-metrics.md`; verificar enlaces.

## 5. Verificación final

- [ ] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa.
- [ ] 5.2 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [ ] 5.3 Probar `/settings/ai` y preferencias con datos simulados; verificar crear/editar/eliminar, default y persistencia.
- [ ] 5.4 Ejecutar `openspec validate add-workout-foundation --strict`; verificar que el cambio queda listo para archivar.

## Workflow follow-up

- Implementar la fase 2: árbol de decisión, prompt, modelo `workout_generation`, endpoint y UI de sugerencia.
- **Fase 2 — prueba pendiente:** intentar crear un workout de fuerza desde MCP con las herramientas disponibles (`createScheduledWorkout`, `createSingleWorkout` o `scheduleWorkout`) y, si se crea, probar su actualización con `updateWorkoutDetails`, `updateScheduledWorkout` y `updateTrainingPlan`. Registrar si COROS permite crear/actualizar fuerza o si solo se puede desde la app; ajustar la fase 3 según el resultado.
- Implementar la fase 3: overrides locales y escritura COROS para create/update cuando el deporte y el plan lo permitan.
- Revisar la limitación de mover/eliminar: MCP no lo soporta; usar **Abrir COROS** cuando corresponda.
