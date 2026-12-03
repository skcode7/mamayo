# Tasks

## 1. API de sincronización

- [x] 1.1 Agregar `days` (1–90, default 5) a `POST /sync/manual` y pasarlo a `ManualSyncService.run(days)`; verificar que actividades y salud usan ese lookback y que planes conservan hoy a +14.
- [x] 1.2 Agregar tests de default 5, valor inicial 20 y validación 0/91; verificar que los fakes reciben los días correctos y que la respuesta conserva los tres ámbitos.

## 2. Cliente y onboarding

- [x] 2.1 Regenerar `schema.d.ts` y cambiar `syncAll(days = 5)` para enviar `days` al endpoint; verificar tipos y que el menú del dashboard sigue usando el default.
- [x] 2.2 Agregar al onboarding el campo “Días a sincronizar” con default 20 y validación 1–90; verificar lectura, foco, ayuda y 360 px/escritorio.
- [x] 2.3 Implementar las fases guardar → sincronizar, mostrar progreso y, si falla, ofrecer **Reintentar** y **Continuar al dashboard** sin reenviar el onboarding.
- [x] 2.4 Verificar que la primera sync usa los días elegidos y que el mensaje de resultado distingue completo, parcial y error.

## 3. Documentación

- [x] 3.1 Documentar en `docs/profile.md`, `docs/manual-sync.md` o `docs/coros-mcp-validation.md` y READMEs el default inicial 20, el manual 5 y el rango fijo de planes.
- [x] 3.2 Verificar que la documentación aclara que la tabla de parámetros queda para un cambio posterior y que los días iniciales no se persisten.

## 4. Verificación final

- [x] 4.1 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa.
- [x] 4.2 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [x] 4.3 Probar el onboarding con sync simulada: éxito, fallo con reintento y continuación al dashboard; verificar progreso y que el perfil queda completo.
- [x] 4.4 Ejecutar `openspec validate add-initial-sync-days --strict`; verificar que el cambio queda listo para archivar.

## Workflow follow-up

- Archivar el cambio después de revisar el flujo de primera sincronización.
- Mover los default 20/5 y el rango de planes a una tabla de parámetros en un cambio posterior.
- Evaluar una sincronización en background si los 20 días con FIT resultan demasiado lentos en producción.
