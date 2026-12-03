# Design

## Context

Ver `proposal.md - Why`.

La PWA ya tiene un manifest en `apps/web/vite.config.ts`, iconos genéricos en
`apps/web/static/`, un `favicon.svg` y enlaces en `apps/web/src/app.html`. El menú de
usuario dibuja hoy un SVG inline con la marca, sin archivo versionado. La skill de
identidad y su fila en README están creadas localmente pero sin commitear. El set
aprobado `01-zancada` vive en `out/identidad-visual/iconos/01-zancada/`, que está
ignorado por Git.

## Goals / Non-Goals

**Goals:**

- Versionar el set aprobado y usarlo en favicon, PWA y menú de usuario.
- Mantener un único origen de verdad para los activos y evitar duplicados obsoletos.
- Incorporar la skill y documentar la regla de `out/` no versionado.
- Conservar accesibilidad, tamaño táctil y el resto del encabezado.

**Non-Goals:**

- Rediseñar la marca o generar nuevas variantes.
- Cambiar layout, navegación, auth, API o comportamiento funcional.
- Introducir theming automático claro/oscuro para toda la aplicación.
- Versionar la galería de `out/` ni sus referencias locales.

## Decisions

### 1. Carpeta canónica `static/brand/zancada/`

Se copia el set completo aprobado a `apps/web/static/brand/zancada/`. La carpeta
conserva las variantes clara/oscura y todos los tamaños para futuras piezas y para que
la fuente no dependa de `out/`.

Alternativas:

- Copiar solo los seis archivos usados: menos peso, pero se pierden variantes
  aprobadas y la relación con la galería.
- Servir directamente desde `out/`: imposible, está ignorado por Git y no se despliega.

### 2. Variantes por superficie

- **Favicon, apple-touch y PWA:** variante clara. La interfaz y el fondo del manifest
  son claros (`#fafaf9`); el icono claro mantiene legibilidad en la pestaña y en la
  pantalla de inicio.
- **Menú de usuario:** variante oscura. El botón es blanco y la marca oscura da
  contraste sin depender del tema del sistema.

El maskable usa la variante clara con fondo a sangre y contenido al 82 %.

### 3. Rutas canónicas y compatibilidad

El manifest apunta a `/brand/zancada/zancada-claro-192.png`,
`/brand/zancada/zancada-claro-512.png` y
`/brand/zancada/zancada-maskable-claro-512.png`.

Se mantienen rutas convencionales para navegador e iOS:

- `static/favicon.svg` ← `zancada-claro.svg`.
- `static/favicon.ico` ← `zancada-claro.ico`.
- `static/apple-touch-icon.png` ← `zancada-apple-touch-claro-180.png`.

Los antiguos `pwa-192x192.png`, `pwa-512x512.png` y `pwa-maskable-512x512.png` se
eliminan para no dejar dos juegos de iconos. `app.html` declara SVG, ICO y
apple-touch-icon; el manifest queda en `vite.config.ts`.

Alternativa: conservar los nombres `pwa-*.png`. Se descarta porque duplicaría archivos
y ocultaría la relación con el set `zancada`.

### 4. Menú de usuario con activo versionado

`UserMenu.svelte` usa una imagen del SVG oscuro versionado en lugar del SVG inline.
El botón conserva `aria-label="Menú de usuario"`, `aria-expanded`, `aria-haspopup`,
foco visible y tamaño de 40 px. La imagen es decorativa (`alt=""`, `aria-hidden`),
porque la etiqueta accesible ya está en el botón.

### 5. Skill y documentación en el mismo cambio

La skill `.opencode/skills/svg-logo-designer/SKILL.md`, la fila de README y la nota de
`docs/web.md` se commitean junto con los activos. Así la regla de uso, la fuente y la
integración quedan en el mismo cambio y no se separan de los iconos.

## Risks / Trade-offs

- **PWA con iconos cacheados** → el manifest cambia de rutas; probar instalación nueva
  y documentar que puede hacer falta reinstalar o limpiar caché.
- **Duplicación favicon/apple-touch** → son rutas convencionales; se documenta que la
  fuente canónica es `brand/zancada/`.
- **Peso del repositorio** → se versiona el set completo; son archivos pequeños y
  evitan perder variantes aprobadas.
- **SVG externo en el menú** → una petición estática adicional; queda cacheada y evita
  duplicar paths inline.
- **Maskable mal recortado** → verificar a 512, 192, 64, 32 y 16 px y revisar la zona
  segura antes de cerrar.

## Migration Plan

1. Copiar el set aprobado desde `out/identidad-visual/iconos/01-zancada/`.
2. Actualizar favicon, ICO, apple-touch, manifest y enlaces de `app.html`.
3. Reemplazar el SVG inline del menú por el activo oscuro versionado.
4. Incorporar skill, README y documentación.
5. Ejecutar `pnpm check`, `pnpm build`, revisar PWA y capturas en 360 px/escritorio.
6. Rollback: restaurar los iconos y enlaces anteriores desde Git; la marca no afecta
   datos ni API.

## Open Questions

Ninguna.
