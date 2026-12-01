# Tasks

## 1. Dashboard conciso

- [x] 1.1 Centralizar las URLs de COROS, los tipos de running y los umbrales de sueño/VFC en constantes; verificar que `pnpm check` pase.
- [x] 1.2 Quitar “Por deporte”, “Salud” y “Plan y próximas sesiones” y reorganizar la pantalla en dos grupos de cuatro tarjetas; verificar a 360 px y en escritorio sin desborde.
- [x] 1.3 Implementar las tarjetas de próximo workout, sueño promedio, VFC/HRV promedio y distancia de running; verificar formato, etiqueta “Bajo” y color rojo en los umbrales.
- [x] 1.4 Limitar actividades recientes a tres y cambiar “Ver todas” para que navegue a `/activities`; verificar que no abra COROS.

## 2. Atajos y navegación

- [x] 2.1 Agregar el botón de COROS en el encabezado y el enlace “Ver todos” del próximo workout; verificar URL, pestaña nueva y `rel="noopener noreferrer"`.
- [x] 2.2 Agregar “Ver todas” en competencias, la función de cliente para `GET /competitions` y la ruta `/competitions` con tabla semántica y primera página vía `limit`/`offset`; verificar filas, vacío, error y vuelta al dashboard.
- [x] 2.3 Implementar “Cargar más” e infinite scrolling con `IntersectionObserver`, guard de carga y offset por cantidad cargada; verificar que agregue páginas sin duplicados, que conserve filas si falla una página y que se detenga al llegar al total.
- [x] 2.4 Agregar la función de cliente para `GET /activities` y la ruta `/activities` con tabla semántica, primera página vía `limit`/`offset`, vacío, error y vuelta al dashboard.
- [x] 2.5 Implementar paginación, “Cargar más” e infinite scrolling en `/activities`; verificar páginas sin duplicados, error de página siguiente y acciones de notas/IA como “Próximamente”.

## 3. Acciones flotantes

- [x] 3.1 Agregar las acciones flotantes de notas y planificación IA con un diálogo accesible de “Próximamente”; verificar teclado, foco y que no se solicite micrófono ni se haga ninguna petición.

## 4. Documentación y verificación final

- [x] 4.1 Actualizar `docs/web.md`, `apps/web/README.md` y el README principal con el dashboard conciso, los atajos, las tablas paginadas de `/competitions` y `/activities`, y las acciones pendientes; verificar que los comandos y rutas documentados existan.
- [x] 4.2 Ejecutar `pnpm check` y `pnpm build`; verificar que no haya errores de tipos ni de build.
- [x] 4.3 Ejecutar las verificaciones de Playwright para enlaces, umbrales, rutas de competencias y actividades, paginación, estados y acciones flotantes; verificar que todas pasen.
- [x] 4.4 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker después de los cambios.
- [x] 4.5 Ejecutar `openspec validate refine-web-dashboard --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio después de revisar la nueva versión en el navegador.
- La grabación real de notas y el modo de planificación IA quedan para cambios del Hito 3.
