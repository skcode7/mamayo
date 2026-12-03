# Tasks

## 1. Activos de marca

- [x] 1.1 Copiar el set aprobado `01-zancada` a `apps/web/static/brand/zancada/` con variantes clara y oscura; verificar SVG, ICO, PNG 16/32/64/192/512, apple-touch 180 y maskable 512.
- [x] 1.2 Copiar `favicon.svg`, `favicon.ico` y `apple-touch-icon.png` a las rutas convencionales de `apps/web/static/`; verificar que abren y que no queda ningún archivo de `out/` versionado.
- [x] 1.3 Eliminar los antiguos `pwa-192x192.png`, `pwa-512x512.png` y `pwa-maskable-512x512.png`; verificar que no queden referencias huérfanas.

## 2. Integración PWA y menú

- [x] 2.1 Actualizar `apps/web/src/app.html` con favicon SVG, ICO y apple-touch-icon; verificar las tres etiquetas y el `theme-color`.
- [x] 2.2 Apuntar el manifest de `apps/web/vite.config.ts` a `/brand/zancada/...` para 192, 512 y maskable; verificar el manifest generado y que los tres iconos respondan `200` en `pnpm preview`.
- [x] 2.3 Reemplazar el SVG inline de `UserMenu.svelte` por la variante oscura versionada; verificar `aria-label`, apertura del menú, foco visible y 360 px/escritorio sin desbordes.
- [x] 2.4 Revisar el maskable y los tamaños 16/32/64/192/512; verificar que la marca se lee a 16 px y que el contenido queda dentro de la zona segura.

## 3. Skill y documentación

- [x] 3.1 Incorporar `.opencode/skills/svg-logo-designer/SKILL.md` y la fila de README; verificar que el enlace relativo abre y que la skill describe paleta, formatos, exportación e integración.
- [x] 3.2 Actualizar `docs/web.md` y `apps/web/README.md` con la fuente `brand/zancada/`, la elección clara/oscura y la regla de no versionar `out/`; verificar enlaces y comandos.
- [x] 3.3 Verificar que `README.md`, `UserMenu.svelte` y la skill queden incluidos en el mismo cambio y no como cambios sueltos.

## 4. Verificación final

- [x] 4.1 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores y build correcto.
- [x] 4.2 Probar la PWA en `pnpm preview`: manifest, service worker, favicon, apple-touch e instalación; verificar iconos nuevos y ausencia de 404.
- [x] 4.3 Revisar dashboard y menú de usuario en 360 px y escritorio; verificar jerarquía, foco, teclado y ausencia de desbordes.
- [x] 4.4 Ejecutar `openspec validate add-zancada-brand --strict`; verificar que el cambio queda listo para archivar.

## Workflow follow-up

- Archivar el cambio después de la revisión visual y de la instalación PWA.
- La galería y las demás variantes de `out/` siguen siendo material local, fuera de Git.
