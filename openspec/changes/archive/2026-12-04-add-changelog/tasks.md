# Tasks

## 1. Historial como fuente única

- [x] 1.1 Crear `CHANGELOG.md` en la raíz con encabezado, convención Keep a Changelog y la versión 0.6.0 de este cambio; verificar que el Markdown respeta encabezados `## [x.y.z] - YYYY-MM-DD` y secciones permitidas.
- [x] 1.2 Agregar las versiones retrospectivas 0.1.0 a 0.5.0 agrupadas por tema, con cada ítem referenciando su change archivado; verificar que los 23 changes de `openspec/changes/archive/` aparecen al menos una vez como `change: <nombre>`.
- [x] 1.3 Redactar los ítems en español de Ecuador, con verbos en tercera persona y sin voseo; verificar leyendo el archivo completo.

## 2. Generación y verificación del JSON

- [x] 2.1 Crear `scripts/changelog-to-json.mjs` sin dependencias que parsee el Markdown, valide estructura, orden y duplicados, y escriba el JSON con orden canónico y sin fecha de generación; verificar ejecutándolo dos veces y comparando que el archivo no cambia.
- [x] 2.2 Implementar el modo `--check` que compara sin escribir y falla si el JSON difiere; verificar editando una entrada del Markdown y comprobando el código de salida 1.
- [x] 2.3 Implementar la validación de cobertura de changes archivados; verificar que un change de `archive/` sin referencia en el historial produce un error que nombra el change.
- [x] 2.4 Generar `apps/web/src/lib/changelog.generated.json` y confirmar que la PWA puede importarlo con `resolveJsonModule`; verificar con `pnpm check` en `apps/web`.
- [x] 2.5 Agregar `changelog:build` y `changelog:check` a `apps/web/package.json`; verificar que ambos comandos corren desde `apps/web` y que `changelog:check` termina sin errores con el archivo generado.

## 3. Vista de Novedades en la PWA

- [x] 3.1 Crear `apps/web/src/routes/novedades/+page.svelte` que lea el JSON importado y muestre versiones, fecha, secciones e ítems de más reciente a más antigua; verificar visualmente con datos reales.
- [x] 3.2 Añadir encabezado con la versión más reciente, título «Novedades» y «Volver» en la zona derecha que navegue al dashboard; verificar en 360 px y en escritorio.
- [x] 3.3 Implementar el estado de «visto» en `localStorage` (`mamayo.changelog.lastSeen`) con comparación semántica por componentes y el mensaje de vacío; verificar que al abrir la página se guarda la versión y que `0.10.0` se considera mayor que `0.9.0`.
- [x] 3.4 Agregar la entrada **Novedades** en `UserMenu.svelte` con texto en negrita, indicador naranja cuando haya versión no leída, cierre del menú y navegación a `/novedades`; verificar apertura, navegación y desaparición del indicador después de visitar la página.
- [x] 3.5 Revisar accesibilidad y composición: foco visible, operación con Tab y Enter, contraste y jerarquía de encabezados; verificar en 360 px y escritorio según las reglas de `AGENTS.md`.

## 4. Documentación y nombres

- [x] 4.1 Renombrar `docs/changelog.md` a `docs/coros-changelog-watch.md` y actualizar las tres referencias en `README.md` y `docs/production.md`; verificar que no quedan enlaces rotos buscando `docs/changelog.md`.
- [x] 4.2 Agregar `CHANGELOG.md` a la tabla de documentación del README y una sección breve sobre la vista de Novedades en `docs/web.md`; verificar que los comandos documentados existen en `package.json`.
- [x] 4.3 Agregar en `AGENTS.md` la convención de mantenimiento: al archivar un change, agregar su entrada y ejecutar `changelog:build`; verificar que la regla no duplica contenido del README y enlaza a la sección correspondiente.

## 5. Verificación de integración

- [x] 5.1 Ejecutar `pnpm changelog:check` desde `apps/web` y confirmar que falla si se edita el Markdown sin regenerar, y que pasa con el JSON al día.
- [x] 5.2 Ejecutar `pnpm check` y `pnpm build` en `apps/web`; verificar que el JSON generado termina en el bundle y que la ruta `/novedades` se sirve desde `pnpm preview`.
- [x] 5.3 Probar `/novedades` sin conexión con `pnpm build && pnpm preview` y el modo offline de Chrome; verificar que el historial se muestra completo sin llamadas a la API.
- [x] 5.4 Revisar el cambio completo contra `openspec/specs/` y los deltas de `changelog`, `web-changelog` y `web-dashboard`; verificar que cada escenario tiene una comprobación asociada.

## Workflow follow-up

- Archivar el change cuando la revisión esté completa y el historial refleje la versión publicada.
- Verificar que el archivo del change incluye la entrada 0.6.0 y que `changelog:check` pasa antes de archivar.
