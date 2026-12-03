# Tasks

## 1. Dockerfile y servidor web

- [x] 1.1 Añadir `apps/web/Dockerfile` multi-stage y `apps/web/nginx.conf`; verificar que la imagen se construye con `docker build --build-arg PUBLIC_API_URL=https://fitapi.carlosencalada.dev -f apps/web/Dockerfile apps/web`.
- [x] 1.2 Ejecutar `pnpm check` y `pnpm build` con `PUBLIC_API_URL`; levantar la imagen y verificar `/`, `/login`, `/activities`, `/_app/env.js`, `sw.js`, `manifest.webmanifest` y que un asset inexistente responda `404`.
- [x] 1.3 Actualizar `docs/production.md` con base directory, puerto, build arg y recurso final `mamayo-app`; verificar que los pasos y comandos coincidan con el Dockerfile.

## 2. Migración y despliegue en Coolify

- [ ] 2.1 Configurar y desplegar el recurso Dockerfile existente desde `skcode7/mamayo:main`, con base `/apps/web`, `PUBLIC_API_URL=https://fitapi.carlosencalada.dev` como build arg y dominio temporal; verificar las rutas cliente y recursos PWA antes de mover el dominio público.
- [ ] 2.2 Mover `fit.carlosencalada.dev` al recurso validado, dejar el nombre final `mamayo-app` y retirar el recurso web estático anterior; verificar con `coolify app list` que no quede otro recurso web de Mamayo ni uno llamado `mamayo-web-runtime`, y con HTTPS que `/`, `/login` y `/activities` respondan correctamente.
