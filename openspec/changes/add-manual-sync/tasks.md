# Tasks

## 1. Sincronización completa

- [x] 1.1 Implementar el servicio de sincronización completa que ejecute actividades, salud y planes con resultado por ámbito; verificar éxito, fallo parcial y COROS no conectado.
- [x] 1.2 Exponer `POST /sync/manual` con el esquema de respuesta; verificar que no cree worker ni programe ejecuciones futuras.
- [x] 1.3 Agregar tests del servicio y del endpoint; verificar contadores, errores y que un ámbito fallido no oculte los demás.

## 2. Dashboard

- [x] 2.1 Agregar la acción **Sincronizar** al encabezado del dashboard con estado de carga, bloqueo y resultado/error; verificar que recargue el resumen al terminar.
- [x] 2.2 Verificar el estado sin conexión y que no se envíen solicitudes duplicadas.
- [x] 2.3 Documentar el flujo manual en `docs/web.md` y README; verificar que coincida con la interfaz.

## 3. Próximo workout

- [x] 3.1 Crear un helper compartido para la primera sesión desde una fecha con opción de excluir completadas; verificar estados nulos, completados y futuros.
- [x] 3.2 Usar el helper en el dashboard; verificar el caso del 2-dic completado y 4-dic pendiente.
- [x] 3.3 Usar el helper en el contexto actual del análisis y mantener la lectura histórica con completadas; verificar ambos casos.

## 4. Verificación final

- [x] 4.1 Ejecutar `uv run pytest` en `apps/api/` y verificar toda la suite.
- [x] 4.2 Ejecutar una sincronización manual real y verificar actividades, salud, planes y próximo workout.
- [x] 4.3 Ejecutar `pnpm check` y `pnpm build` en `apps/web/` y verificar la PWA.
- [x] 4.4 Ejecutar `openspec validate add-manual-sync --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar `add-manual-sync` después de la revisión de la beta.
- Dejar worker, reglas automáticas y Configuración para un cambio posterior.
- Auth OTP y perfil/onboarding se planifican y aplican en cambios separados.
