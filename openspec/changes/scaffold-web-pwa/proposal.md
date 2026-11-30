# Proposal

## Why

El dashboard ya existe como API, pero solo se puede consultar con `curl`. La PWA es
la superficie principal del producto y el Hito 1 exige un historial visible. Este
cambio crea la primera aplicación web y muestra el resumen con datos reales.

## What Changes

- Crear `apps/web/` con SvelteKit 2, Svelte 5, TypeScript y modo SPA.
- Configurar `adapter-static` con `fallback: index.html` y Tailwind CSS.
- Generar tipos desde el OpenAPI y consumir `GET /dashboard/summary` con un cliente
  tipado.
- Pantalla de dashboard con selector de periodo (7, 28 o 90 días) y secciones de
  actividades, salud, plan, próximas sesiones y competencias.
- Estados de carga, error con reintento y base vacía.
- Layout mobile-first y adaptable a escritorio.
- PWA instalable con manifest, iconos y service worker que precarga el shell.
- Documentación de desarrollo, variables y comportamiento PWA.
- Sin autenticación, sin escrituras offline, sin Dexie, sin gráficos, sin pantalla
  de historial y sin despliegue Docker en este cambio.

## Capabilities

### New Capabilities

- `web-dashboard`: shell de la PWA y pantalla de resumen que consume el dashboard.

### Modified Capabilities

Ninguna.

## Impact

- Nuevo proyecto `apps/web/` con `package.json`, `pnpm-lock.yaml` y configuración de
  SvelteKit, Tailwind y PWA.
- Nuevas dependencias frontend: SvelteKit, Svelte, Vite, Tailwind, `vite-plugin-pwa`,
  `openapi-typescript` y `openapi-fetch`.
- Nueva variable `PUBLIC_API_URL`.
- Sin cambios en la API ni en la base de datos.
- Documentación en `docs/web.md`, README y `apps/web/README.md`.
