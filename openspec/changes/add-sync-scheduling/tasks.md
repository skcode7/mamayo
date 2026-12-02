# Tasks

## 1. Worker, dependencia y modelo

- [ ] 1.1 Agregar `procrastinate`, crear las tablas `sync_schedule` y `sync_schedule_run`, sembrar las reglas por defecto y agregar el servicio `worker` en Docker Compose; verificar migraciones y arranque del worker.
- [ ] 1.2 Implementar el modelo y repositorio de reglas/ocurrencias con validación de días, hora, zona y estado; verificar reglas válidas, inválidas y desactivadas.

## 2. Evaluación y sincronización

- [ ] 2.1 Implementar la evaluación de ventanas cada cinco minutos en `America/Guayaquil` con unique por regla/horario; verificar que dos ticks seguidos no dupliquen la ocurrencia.
- [ ] 2.2 Implementar la tarea de sincronización completa (actividades con FIT/detalle, salud y planes) con estado por ámbito y continuación ante fallos; verificar un fallo parcial.
- [ ] 2.3 Implementar el lock de exclusión mutua para automática y manual; verificar que dos ejecuciones simultáneas no se solapen.
- [ ] 2.4 Exponer `GET/POST/PATCH/DELETE /sync/schedules`, `GET /sync/status` y `POST /sync/run`; verificar CRUD, estado y sincronización manual.
- [ ] 2.5 Implementar reintentos del worker y registro de estado final; verificar un fallo transitorio y una ocurrencia omitida.

## 3. Perfil y Configuración

- [ ] 3.1 Crear `/profile` con encabezado y sección Configuración, y agregar el enlace desde el dashboard; verificar navegación y volver.
- [ ] 3.2 Implementar el editor de reglas con lista, alta, edición, activar/desactivar y eliminación; verificar validación y actualización sin recargar.
- [ ] 3.3 Implementar “Sincronizar ahora”, última ejecución, estado por ámbito y próximas ventanas; verificar carga, error, vacío y sin conexión.
- [ ] 3.4 Revisar Configuración en 360 px y escritorio: tarjetas, foco visible, teclado y sin desbordes; verificar accesibilidad.
- [ ] 3.5 Documentar la configuración, el worker y el flujo manual en `docs/sync-scheduling.md`, `docs/web.md` y README; verificar que los comandos funcionen.

## 4. Próximo workout

- [ ] 4.1 Crear un helper compartido para la primera sesión desde una fecha, con opción de excluir completadas; verificar sesiones completadas y futuras.
- [ ] 4.2 Usar el helper en el dashboard para mostrar la próxima sesión no completada; verificar el caso del 2-dic completado y 4-dic pendiente.
- [ ] 4.3 Usar el helper en el contexto actual del análisis; verificar que la recomendación no repita la sesión ya hecha.
- [ ] 4.4 Mantener la lectura histórica del análisis incluyendo sesiones completadas posteriores a la actividad; verificar que no cambie el pasado.

## 5. Verificación final

- [ ] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar toda la suite.
- [ ] 5.2 Ejecutar una sincronización manual real y una ocurrencia automática simulada; verificar actividades, salud, planes y próximo workout.
- [ ] 5.3 Ejecutar `pnpm check` y `pnpm build` en `apps/web/` y verificar la PWA, el manifest y el service worker.
- [ ] 5.4 Ejecutar `openspec validate add-sync-scheduling --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Implementar y archivar `add-sync-scheduling` después de revisar una ejecución automática.
- Evaluar notificaciones push y autenticación en cambios posteriores.
- Validar el plan con descripciones completas, no solo códigos, cuando COROS lo permita.
