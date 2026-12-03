# Proposal

## Why

La identidad visual aprobada de Mamayo (`01-zancada`) vive solo en `out/`, que está
ignorado por Git. La PWA sigue usando iconos genéricos y el menú de usuario dibuja una
marca inline que no está versionada. Además, la skill de diseño SVG y su referencia en
README están sin commitear. Sin este cambio, los activos pueden perderse y la
instalación, el favicon y el menú no comparten la misma marca.

## What Changes

- Versionar el set aprobado `01-zancada` en `apps/web/static/brand/zancada/`:
  - Variantes clara y oscura.
  - SVG, ICO, PNG de 16/32/64/192/512.
  - Apple-touch de 180 px.
  - Maskable de 512 px.
- Integrar la marca en la PWA:
  - Reemplazar `favicon.svg` por la variante clara.
  - Agregar `favicon.ico` y `apple-touch-icon.png`.
  - Reemplazar los iconos 192, 512 y maskable del manifest.
  - Actualizar `app.html` y `vite.config.ts`.
- Usar la variante oscura de zancada en el botón del menú de usuario, en lugar del SVG
  inline genérico.
- Incorporar la skill `.opencode/skills/svg-logo-designer/SKILL.md` y su fila en la
  tabla de skills del README.
- Documentar la fuente de los iconos y la regla de no versionar `out/`.
- No cambiar comportamiento funcional, API, auth, sync ni perfil.

## Capabilities

### New Capabilities

- `web-brand`: activos de marca versionados, favicon e iconos de instalación PWA,
  marca accesible en el menú de usuario y skill/documentación de identidad visual.

### Modified Capabilities

- Ninguna.

## Impact

- `apps/web/static/brand/zancada/` y los iconos raíz de `apps/web/static/`.
- `apps/web/src/app.html`.
- `apps/web/vite.config.ts` (manifest de la PWA).
- `apps/web/src/lib/components/UserMenu.svelte`.
- `.opencode/skills/svg-logo-designer/SKILL.md`.
- `README.md` y `docs/web.md`.
- Sin cambios en API, base de datos ni dependencias.
- La identidad instalada cambia: puede requerir reinstalar la PWA o limpiar caché para
  ver los iconos nuevos.
- `out/identidad-visual/` sigue fuera de Git; solo se copian los activos aprobados.
