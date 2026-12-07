# Tasks

## 1. P0 — actualización de la PWA

- [x] 1.1 Registrar el service worker con `updateViaCache: 'none'`, comprobar actualizaciones al abrir/volver a la app y detectar `controllerchange`/`registration.waiting`; implementar el banner **Nueva versión disponible** con **Actualizar** y verificar con `pnpm check`.
- [x] 1.2 Verificar el aviso con dos builds locales/preview; comprobar que no aparece en la primera instalación y que no recarga solo mientras hay un formulario abierto.
- [x] 1.3 Eliminar `FloatingActions.svelte`, su uso en el dashboard y sus referencias en `docs/web.md`; verificar que no queden restos y que el dashboard se vea bien en 360 px y escritorio.
- [x] 1.4 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores y documentar en `docs/web.md` el aviso de actualización.

## 2. Inicio compacto

- [x] 2.1 Renombrar la pantalla a **Inicio**, quitar los selectores 7/28/90 y el texto “Periodo” con fechas; fijar el resumen en 10 días y verificar que ritmo y sueño usen ese periodo.
- [x] 2.2 Quitar las tarjetas de actividades, distancia, duración, HRV y running, y las secciones de actividades/competencias recientes; verificar que Inicio muestre solo objetivo semanal, próximo workout, ritmo, sueño y última actividad.
- [x] 2.3 Agregar la tarjeta **Última Actividad** con deporte, fecha y métricas; al activarla abrir el modal de análisis del listado mediante `/activities?analysis=<id>` y **Ver todas** hacia `/activities`; verificar 360 px y escritorio.
- [x] 2.4 Mover “Actualizado…” encima del footer, agregar Competencias al menú de usuario y quitar la negrita de Novedades; verificar navegación y cierre del menú.
- [x] 2.5 Documentar Inicio y los accesos del menú en `docs/web.md` y verificar los enlaces.

## 3. Fecha local del objetivo

- [x] 3.1 Calcular la semana actual y anterior con la fecha local del perfil en `goals` y `dashboard`; verificar con un domingo 20:07 en Ecuador que la semana no avance antes de medianoche.
- [x] 3.2 Agregar pruebas de servicio y dashboard para el cambio de día UTC y ejecutar `uv run pytest` en los módulos afectados.

## 4. Ajustes de IA

- [x] 4.1 Dejar un solo **Agregar modelo** fuera del listado y quitar los botones por grupo; verificar que el formulario permita elegir el tipo de uso.
- [x] 4.2 Agregar razonamiento `high` y centrar el modal en escritorio; verificar con Playwright que el diálogo quede centrado y que las opciones sean bajo, medio y alto.
- [x] 4.3 Actualizar `docs/ai.md` con la creación única y el razonamiento alto; dejar anotado el catálogo de OpenRouter como plan posterior.

## 5. Novedades

- [x] 5.1 Paginar la vista de Novedades en bloques de cinco versiones con anterior/siguiente y contador; verificar que no se pierdan versiones y que 360 px no se desborde.

## 6. Modal de análisis

- [x] 6.1 Mover **Cerrar** y **Generar/Regenerar análisis** a una fila al final y quitar el encabezado “Último análisis”.
- [x] 6.2 Convertir el detalle por minuto a la hora local del navegador y verificar con una zona horaria de Ecuador.
- [x] 6.3 Guardar la retroalimentación general al perder el foco, quitar su botón y mostrar el estado; verificar con Playwright.

## 7. Verificación final

- [x] 7.1 Ejecutar `uv run pytest` en `apps/api/`, `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [x] 7.2 Revisar Inicio, Ajustes de IA, Novedades y el modal de análisis en 360 px y escritorio; verificar foco, estados y ausencia de desbordes.
- [x] 7.3 Ejecutar `openspec validate stabilize-1-0 --strict` y actualizar la documentación pendiente.

## Workflow follow-up

- Desplegar P1 junto con P0 y verificar en producción.
- Usar la app unos días y recoger fricción antes de archivar el change.
- Al cerrar, actualizar `CHANGELOG.md` y archivar `stabilize-1-0`.

## 8. Correcciones de revisión

- [x] 8.1 Cambiar “Volver al dashboard” por “Volver a inicio” en las pantallas; verificar que no quede el texto anterior.
- [x] 8.2 Agregar razonamiento `none` y ubicar el icono del menú de usuario en la esquina superior derecha en 360 px; verificar en móvil y escritorio.
