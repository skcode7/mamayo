# Tasks

## 1. Scaffold y toolchain

- [x] 1.1 Crear `apps/web/` con SvelteKit 2, Svelte 5 y TypeScript; verificar `pnpm install` y `pnpm check`.
- [x] 1.2 Configurar modo SPA (`ssr = false`), `adapter-static` con `fallback: index.html` y Tailwind CSS; verificar `pnpm build`.
- [x] 1.3 Agregar `PUBLIC_API_URL` y `apps/web/.env.example`; verificar el valor predeterminado y un override en build.

## 2. Cliente API y dashboard

- [x] 2.1 Agregar `openapi-typescript` y `openapi-fetch`, crear el script `generate:api` y generar el schema desde la API local; verificar `pnpm check`.
- [x] 2.2 Implementar el cliente tipado y los formateadores de distancia, duración, ritmo y fecha; verificar `pnpm check`.
- [x] 2.3 Implementar la pantalla de dashboard con carga, error con reintento, estado vacío, selector 7/28/90 y todas las secciones; verificar contra la API real en `pnpm dev`.
- [x] 2.4 Adaptar el layout a móvil y escritorio con encabezados semánticos, foco visible y controles por teclado; verificar a 360 px y en escritorio.

## 3. PWA

- [x] 3.1 Configurar `vite-plugin-pwa` con manifest, iconos 192/512 y precache del shell; verificar que `pnpm build` emita manifest y service worker y que `pnpm preview` los sirva.
- [x] 3.2 Mostrar un aviso de conexión cuando no haya red y mantener el shell disponible; verificar con el modo offline del navegador.

## 4. Documentación y verificación final

- [x] 4.1 Crear `docs/web.md` y `apps/web/README.md`, y actualizar el README principal con instalación, scripts, variables y comportamiento PWA; verificar que los comandos documentados funcionen.
- [x] 4.2 Ejecutar `pnpm check` y `pnpm build`, y probar el dashboard contra la API real; verificar que no haya errores de tipos ni de build.
- [x] 4.3 Verificar que `dist/` no contenga tokens, claves ni credenciales y que `PUBLIC_API_URL` se pueda cambiar sin tocar código.
- [x] 4.4 Ejecutar `openspec validate scaffold-web-pwa --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio después de revisar el dashboard en el navegador.
- El Dockerfile/nginx, el historial, los gráficos y la autenticación quedan para cambios posteriores.
