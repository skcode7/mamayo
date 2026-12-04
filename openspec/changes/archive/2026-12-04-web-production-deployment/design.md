# Design

## Context

Ver `proposal.md` para la motivación. `apps/web` usa SvelteKit con `adapter-static` y genera `build/`; el proyecto requiere Node 22 o superior y declara pnpm 12.3.4. Coolify sirve recursos con build pack **Static** sin compilar el frontend. El recurso `mamayo-web-runtime` ya existe con build pack Dockerfile y base `/apps/web`, pero su primer build falló porque el repositorio aún no contiene un Dockerfile.

La CLI de Coolify no permite cambiar el build pack ni editar el Nginx de una app Git-backed; por eso la configuración de construcción y servido debe quedar versionada en el repo. El objetivo operacional confirmado es dejar el recurso web final con nombre `mamayo-app`, conservar `fit.carlosencalada.dev` y no modificar estudIA.

## Goals / Non-Goals

**Goals:**
- Producir la salida estática en una imagen reproducible desde el código versionado.
- Servir rutas SvelteKit como `/login` al abrirlas o recargarlas directamente.
- Publicar la URL de API como configuración pública de build y no incluir secretos en la imagen web.
- Reutilizar el recurso Dockerfile existente, probarlo antes del cambio de dominio y dejarlo como `mamayo-app`.

**Non-Goals:**
- Cambiar el adaptador SvelteKit, el funcionamiento de autenticación o el contrato de la API.
- Desplegar un worker, cambiar PostgreSQL o configurar Backblaze/OpenRouter.
- Modificar recursos o código del proyecto estudIA.

## Decisions

### Construir desde un Dockerfile versionado

Añadir `apps/web/Dockerfile` multi-stage: Node 22 para habilitar Corepack, instalar con `pnpm install --frozen-lockfile` y generar `build/`; Nginx Alpine sirve esa carpeta en el puerto 80. Corepack respeta `packageManager: pnpm@12.3.4`, evitando una versión global flotante.

Alternativas consideradas: mantener el build pack **Static** (no ejecuta el build); cambiar a Nixpacks y ajustar su tipo de sitio SPA desde la UI (no queda toda la configuración en Git y la CLI no expone ese ajuste); guardar un Dockerfile inline en Coolify (el update de la app Git-backed fue rechazado por validación). El Dockerfile versionado hace reproducible la configuración con la CLI.

### Separar build y runtime; configurar API solo en build

Declarar `ARG PUBLIC_API_URL` y pasarlo al entorno del stage de build antes de `pnpm build`. Esta es una URL pública ya usada por el cliente de SvelteKit; credenciales de API, base de datos y proveedores no se pasan al frontend ni al Docker build.

### Nginx con fallback controlado

Añadir una configuración versionada que sirva archivos existentes y responda `404` para recursos estáticos inexistentes, pero devuelva `index.html` para rutas de cliente. Desactivar caché para `index.html`, `/_app/env.js`, `sw.js` y `manifest.webmanifest` para facilitar que el service worker detecte builds nuevos.

### Migrar el recurso sin cambiar el dominio antes de validar

Construir y probar `mamayo-web-runtime` primero con su dominio temporal de Coolify. Cuando el build y las rutas estén verificados, mover `fit.carlosencalada.dev`, renombrar el recurso a `mamayo-app` y retirar los recursos web temporales o estáticos de Mamayo. Así se evita dejar dos recursos web activos o conservar el sufijo `-runtime`.

## Risks / Trade-offs

- [Cambios de `PUBLIC_API_URL` requieren reconstruir el bundle] → Mantener la variable como build-time y documentar que el deploy web la incorpora.
- [Una regla Nginx demasiado amplia podría devolver el shell para un asset ausente] → Tratar `_app` y extensiones estáticas con `try_files ... =404` antes del fallback de rutas cliente.
- [El movimiento del dominio puede producir una interrupción breve] → Validar primero el dominio temporal y mover el dominio público al final; conservar el recurso anterior hasta confirmar el nuevo.
- [El historial de PWA puede servir recursos viejos] → Aplicar `Cache-Control: no-cache` a los metadatos de actualización y validar `/sw.js` después del deploy.

## Migration Plan

1. Añadir Dockerfile y configuración Nginx a `apps/web`, actualizar la guía de producción y validar localmente el build con `PUBLIC_API_URL`.
2. Publicar esos cambios en `main`; desplegar `mamayo-web-runtime` con `PUBLIC_API_URL=https://fitapi.carlosencalada.dev` como build arg.
3. Probar el dominio temporal: `/`, `/login`, `/activities`, `/_app/env.js`, `sw.js` y `manifest.webmanifest`; confirmar que un asset inexistente devuelve `404`.
4. Mover `fit.carlosencalada.dev` al recurso validado, cambiar su nombre a `mamayo-app` y retirar el recurso estático anterior y cualquier duplicado temporal de Mamayo.
5. Si el smoke test falla antes del cambio de dominio, conservar el dominio en el recurso actual y corregir el build; si falla después, revertir el dominio al recurso anterior y redeplegar el recurso validado previamente.

## Open Questions

Ninguna.
