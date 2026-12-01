# Tasks

## 1. Dashboard conciso

- [ ] 1.1 Centralizar las URLs de COROS, los tipos de running y los umbrales de sueño/VFC en constantes; verificar que `pnpm check` pase.
- [ ] 1.2 Quitar “Por deporte”, “Salud” y “Plan y próximas sesiones” y reorganizar la pantalla en dos grupos de cuatro tarjetas; verificar a 360 px y en escritorio sin desborde.
- [ ] 1.3 Implementar las tarjetas de próximo workout, sueño promedio, VFC/HRV promedio y distancia de running; verificar formato, etiqueta “Bajo” y color rojo en los umbrales.

## 2. Atajos y navegación

- [ ] 2.1 Agregar el botón de COROS en el encabezado y los enlaces “Ver todos” de próximo workout y actividades recientes; verificar URL, pestaña nueva y `rel="noopener noreferrer"`.
- [ ] 2.2 Agregar “Ver todas” en competencias, la función de cliente para `GET /competitions` y la ruta `/competitions`; verificar listado, vacío, error, reintento y vuelta al dashboard.

## 3. Acciones flotantes

- [ ] 3.1 Agregar las acciones flotantes de notas y planificación IA con un diálogo accesible de “Próximamente”; verificar teclado, foco y que no se solicite micrófono ni se haga ninguna petición.

## 4. Documentación y verificación final

- [ ] 4.1 Actualizar `docs/web.md`, `apps/web/README.md` y el README principal con el dashboard conciso, los atajos, `/competitions` y las acciones pendientes; verificar que los comandos y rutas documentados existan.
- [ ] 4.2 Ejecutar `pnpm check` y `pnpm build`; verificar que no haya errores de tipos ni de build.
- [ ] 4.3 Ejecutar las verificaciones de Playwright para enlaces, umbrales, ruta de competencias, estados y acciones flotantes; verificar que todas pasen.
- [ ] 4.4 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker después de los cambios.
- [ ] 4.5 Ejecutar `openspec validate refine-web-dashboard --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio después de revisar la nueva versión en el navegador.
- La grabación real de notas y el modo de planificación IA quedan para cambios del Hito 3.
