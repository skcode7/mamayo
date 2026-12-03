# Proposal

## Why

La configuración actual de Coolify usa el build pack **Static**, que sirve archivos ya generados y no ejecuta `pnpm build`. En producción termina mostrando la página inicial de Nginx y no resuelve rutas como `/login`; la PWA no queda operativa aunque el recurso aparezca saludable.

## What Changes

- Añadir un Dockerfile versionado para construir la PWA con Node 22, Corepack y pnpm, y servir `build/` con Nginx.
- Configurar fallback de rutas cliente a `index.html` y encabezados de caché adecuados para el service worker, manifest y configuración pública.
- Pasar `PUBLIC_API_URL` como argumento de build, sin incluir secretos en la imagen.
- Documentar el build y la configuración del recurso de Coolify para `fit.carlosencalada.dev`.
- Dejar un único recurso web de Mamayo en el environment, con nombre exacto `mamayo-app`; no conservar `mamayo-web-runtime`.

## Capabilities

### New Capabilities
- `web-static-hosting`: Construcción y publicación en producción de la PWA estática, incluida la resolución de rutas cliente y la configuración pública de la API.

### Modified Capabilities
- Ninguna.

## Impact

- `apps/web/Dockerfile` y configuración de Nginx de la PWA.
- `docs/production.md` (pasos de Coolify, build args y dominio de la web).
- Recurso web de Coolify: Dockerfile, puerto 80, dominio `https://fit.carlosencalada.dev` y nombre final `mamayo-app`.
- No agrega dependencias de aplicación ni modifica la API, la base de datos o el proyecto `estudIA`.
