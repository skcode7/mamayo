# Tasks

## 1. Configuración y degradación de S3

- [x] 1.1 Normalizar `S3_ENDPOINT` y `S3_PUBLIC_ENDPOINT` en `Settings` (recortar espacios, anteponer `https://` si falta el esquema y quitar la barra final); verificar con casos con esquema, sin esquema y con espacios en `apps/api/tests/test_config.py`.
- [x] 1.2 Hacer que `S3Storage` no lance al construir clientes boto3: capturar el error, registrar el detalle en el servidor y exponer `enabled=False` con un motivo seguro; verificar endpoint inválido, configuración ausente y clientes inyectados en `apps/api/tests/test_s3_storage.py`.
- [x] 1.3 Usar el motivo de `S3Storage` en la advertencia de FIT omitido de `SyncService`; verificar que la sincronización de actividades termina `completed`, conserva actividades y no responde error en `apps/api/tests/test_sync_service.py`.
- [x] 1.4 Verificar que `GET /activities/{id}/fit` responde `503` con mensaje seguro cuando S3 no está disponible; agregar el caso en `apps/api/tests/test_activities_router.py`.
- [x] 1.5 Actualizar `docs/production.md` para indicar que los endpoints S3 requieren esquema, que `S3_REGION` debe coincidir con el bucket y que un S3 inválido solo deshabilita el FIT.

## 2. Clasificación de errores de sincronización

- [x] 2.1 Agregar `code` a `SyncError` y una clasificación compartida para COROS no conectado, MCP caído y error inesperado; verificar códigos, estados HTTP y mensajes seguros en pruebas nuevas de `apps/api/tests/test_sync_service.py`.
- [x] 2.2 Aplicar la clasificación en los servicios de actividades, salud y planes; verificar que las pruebas de routers conservan `409`/`502`, agregan `X-Error-Code` y no exponen la excepción interna.
- [x] 2.3 Agregar `code` a `ManualScopeRead` y transformar excepciones no clasificadas en un mensaje seguro con código `scope_failed`, registrando el detalle en el servidor; verificar en `apps/api/tests/test_manual_sync.py` que un ámbito falla sin filtrar el texto interno y que los demás continúan.
- [x] 2.4 Verificar que una dependencia de S3 inválida no impide ejecutar `/sync/manual`: agregar una prueba de integración del router con S3 inválido y comprobar que responde `200` con actividades completas y advertencia de FIT.
- [x] 2.5 Documentar en `docs/activities.md` los códigos de error y la diferencia entre advertencia de FIT y fallo de COROS.

## 3. Presentación en la web

- [x] 3.1 Crear un helper de presentación de sync en `apps/web/src/lib/` que devuelva texto y tono (`success`, `warning`, `error`) para `ManualSyncResult` y `SyncResult`, incluyendo ámbitos fallidos y todas las advertencias.
- [x] 3.2 Usar el helper en el dashboard y el menú de usuario (`routes/+page.svelte`, `lib/components/UserMenu.svelte` si aplica); verificar que una sincronización parcial muestra el ámbito fallido y que un error de S3 no se presenta como error de COROS.
- [x] 3.3 Usar el helper en `/activities` y `SyncButton.svelte`; verificar que las advertencias de FIT se muestran como advertencia, que el listado se conserva y que el mensaje de la API tiene prioridad sobre el texto genérico.
- [x] 3.4 Regenerar `apps/web/src/lib/api/schema.d.ts` con la API local y `pnpm generate:api`; verificar que `ManualScopeRead.code` está tipado y que `pnpm check` no reporta errores.
- [x] 3.5 Actualizar `docs/web.md` con los estados de error y advertencia de la sincronización manual y verificar los enlaces de la sección.

## 4. Verificación final

- [x] 4.1 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa sin fallos.
- [x] 4.2 Ejecutar `pnpm check` y `pnpm build` en `apps/web/` y verificar cero errores.
- [x] 4.3 Simular una configuración S3 inválida en local y verificar que el sync de actividades y `/sync/manual` continúan, que el FIT se omite con advertencia y que no aparece `500`.
- [x] 4.4 Revisar `/activities` y el menú de usuario en 360 px y escritorio; verificar mensajes, foco visible, estados de carga y que los datos ya cargados se conservan.
- [x] 4.5 Ejecutar `openspec validate improve-sync-error-handling --strict` y verificar que el cambio queda listo para revisión.

## Workflow follow-up

- Desplegar API y web juntas y reintentar la sincronización desde `/activities` y desde el menú de usuario.
- Confirmar en Coolify que `S3_ENDPOINT` conserva el esquema `https://` y que `S3_REGION` coincide con el bucket.
- Si el FIT se omite, revisar la advertencia y los logs de la API antes de reintentar; no volver a desplegar solo por un fallo de S3.
