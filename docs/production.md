# Despliegue de producción

**Dominios:** `fit.carlosencalada.dev` (PWA) y `api.carlosencalada.dev` (API).
**Callback OAuth:** `https://api.carlosencalada.dev/integrations/coros/callback`.

## Coolify

1. Registrar el VPS como servidor en Coolify Cloud.
2. Crear dos subdominios DNS: `fit` y `api`.
3. Crear el recurso `api` desde el Dockerfile con base directory `apps/api`.
4. Exponer el puerto `8000` y asignar `api.carlosencalada.dev`.
5. Configurar las variables de entorno del recurso.
6. Ejecutar `alembic upgrade head` como comando de pre-despliegue o al arrancar.

PostgreSQL necesita la imagen con `pgvector` (`pgvector/pgvector:pg18`). Si Coolify
no permite fijar la imagen en su recurso de base de datos, usar un servicio Compose.

## Aplicación web (PWA)

El frontend es una SPA de SvelteKit con `adapter-static` que genera `build/`.
Se construye y sirve desde un Dockerfile versionado en `apps/web/`; Coolify usa
el build pack **Dockerfile** para ejecutar `pnpm build` dentro de la imagen y
Nginx sirve el resultado en el puerto `80`.

### Recurso en Coolify

- **Nombre:** `mamayo-app`
- **Repositorio:** `skcode7/mamayo:main`
- **Base directory:** `apps/web`
- **Dockerfile:** `apps/web/Dockerfile` (ya versionado en el repo)
- **Puerto:** `80`
- **Dominio:** `https://fit.carlosencalada.dev`
- **Build arg:** `PUBLIC_API_URL=https://fitapi.carlosencalada.dev`

El build arg `PUBLIC_API_URL` se inyecta en tiempo de compilación y queda
expuesto en `build/_app/env.js`; no contiene secretos ni credenciales de la API.

### Build local de prueba

```bash
docker build \
  --build-arg PUBLIC_API_URL=https://fitapi.carlosencalada.dev \
  -f apps/web/Dockerfile apps/web \
  -t mamayo-web:test
```

### Rutas que debe responder

| Ruta | Comportamiento esperado |
|---|---|
| `/` | Shell de la PWA (index.html) |
| `/login` | Shell de la PWA, router cliente-side muestra `/login` |
| `/activities` | Shell de la PWA, router cliente-side muestra `/activities` |
| `/sw.js` | Service worker, `Cache-Control: no-cache` |
| `/manifest.webmanifest` | Manifest de la PWA, `Cache-Control: no-cache` |
| `/_app/env.js` | Configuración pública de la API, `Cache-Control: no-cache` |
| `/recurso-inexistente.ext` | `404` (no devuelve `index.html`) |

### Migración del recurso web

1. Desplegar `mamayo-web-runtime` (o el recurso Dockerfile existente) con un
   dominio temporal de Coolify y el build arg de producción.
2. Validar las rutas de la tabla anterior y confirmar `404` para assets
   inexistentes.
3. Mover `fit.carlosencalada.dev` al recurso validado.
4. Renombrar el recurso a `mamayo-app`.
5. Retirar cualquier recurso web estático o temporal de Mamayo que no sea
   `mamayo-app`; verificar con `coolify app list` que no queden duplicados.

Si la validación falla antes de mover el dominio, conservar `fit.carlosencalada.dev`
en el recurso actual, corregir el build y volver a probar. Si falla después del
cambio de dominio, revertir el dominio al recurso anterior y redeplegar el
recurso que pasó la validación.

## Variables de producción

| Variable | Valor |
|---|---|
| `DATABASE_URL` | Cadena de PostgreSQL de producción con driver `psycopg` (`postgresql+psycopg://...`) |
| `COROS_MCP_URL` | URL regional del MCP, por ejemplo `https://mcpus.coros.com/mcp` |
| `COROS_CALLBACK_URL` | `https://api.carlosencalada.dev/integrations/coros/callback` |
| `APP_BASE_URL` | `https://app.carlosencalada.dev` |
| `CORS_ORIGINS` | `https://app.carlosencalada.dev` |
| `TOKEN_ENCRYPTION_KEY` | Clave Fernet de producción |
| `COROS_SCOPE` | `openid mcp.tools offline_access` |
| `S3_ENDPOINT` | Endpoint S3-compatible de Backblaze |
| `S3_PUBLIC_ENDPOINT` | Igual que `S3_ENDPOINT` en producción |
| `S3_BUCKET` | Bucket privado para FIT |
| `S3_ACCESS_KEY` | Application key con permiso de lectura/escritura |
| `S3_SECRET_KEY` | Application key secret |
| `S3_REGION` | Región del bucket |
| `S3_AUTO_CREATE_BUCKET` | `false` en producción |
| `AUTH_EMAIL` | Email del dueño |
| `AUTH_SETUP_TOKEN` | Token del bootstrap si no usas `AUTH_EMAIL` |
| `AUTH_SESSION_DAYS` | `30` |
| `AUTH_COOKIE_SECURE` | `true` |
| `NOPASSME_API_KEY` | Clave de NoPass.me |
| `NOPASSME_API_URL` | `https://api.nopass.me/v1` |
| `OPENROUTER_API_KEY` | Clave de OpenRouter para el análisis con IA |
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` |
| `OPENROUTER_APP_NAME` | `Mamayo` |
| `OPENROUTER_SITE_URL` | `https://app.carlosencalada.dev` |

Si Coolify entrega una URL `postgres://` o `postgresql://`, cambiarla a
`postgresql+psycopg://` para usar el driver instalado.

Generar la clave una sola vez y respaldarla de forma segura:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Si se pierde, las conexiones existentes no se pueden descifrar y hay que volver a
conectar COROS.

## Migraciones

```bash
alembic upgrade head
```

**En Coolify:** El contenedor de la API ejecuta `alembic upgrade head` como parte del
`start_command`, pero en la práctica Coolify no aplica el `start_command` de manera
consistente al iniciar un contenedor existente. Para garantizar que las migraciones
siempre se apliquen, configurar un **post_deployment_command** en Coolify:

1. En la UI de Coolify, en la configuración del recurso `mamayo-api`, establecer:
   - **Post Deployment Command:** `alembic upgrade head`
   - **Container:** `mamayo-api`
2. Alternativa vía CLI/API: actualizar el recurso con `post_deployment_command:
   "alembic upgrade head"` y `post_deployment_command_container: "mamayo-api"`.

Esto ejecuta las migraciones después de cada despliegue, sin depender del
`start_command`. El `start_command` (`sh -c "alembic upgrade head && uvicorn
app.main:app --host 0.0.0.0 --port 8000"`) se mantiene como respaldo.

Rollback completo:

```bash
alembic downgrade base
```

No hay datos deportivos que migrar en esta etapa. El rollback elimina las tablas de
OAuth, actividades y payloads.

## Tarea diaria del changelog

La imagen de la API incluye `scripts/check_changelog.py`. Programar una tarea diaria
en Coolify sobre el contenedor de la API:

```bash
python scripts/check_changelog.py
```

Consulta las fuentes habilitadas de `source_watch`, guarda el snapshot y crea un
evento si el contenido cambió. No modifica la integración ni envía notificaciones.
El comando devuelve `1` si alguna fuente falló; revisar `last_error` en
`GET /integrations/coros/changelog/status`. Ver [`docs/coros-changelog-watch.md`](coros-changelog-watch.md).

## Almacenamiento de FIT

Los archivos se guardan en S3 con la clave `coros/fit/{sport_type}/{external_id}.fit`.
En producción se usa un bucket privado de Backblaze; la API genera URLs firmadas de
300 segundos para descargarlos.

- Crear un bucket privado y una application key con permisos de lectura/escritura.
- Configurar `S3_ENDPOINT` y `S3_PUBLIC_ENDPOINT` con el endpoint de Backblaze,
  incluyendo el esquema `https://`. La API normaliza un endpoint sin esquema, pero la
  variable debe quedar completa en Coolify.
- Configurar `S3_REGION` con la región del bucket (por ejemplo `eu-central-003`); debe
  coincidir con el hostname del endpoint.
- No habilitar acceso público al bucket.
- `S3_AUTO_CREATE_BUCKET=false`; el bucket se crea una sola vez desde la consola.
- Si la configuración de S3 es inválida o el bucket no responde, la API solo omite la
  descarga de FIT y agrega una advertencia; la sincronización de actividades, salud y
  planes continúa.
- Los objetos no se borran al hacer rollback de la base; limpiarlos aparte si se
  descarta la integración.

En local, MinIO expone la API en `localhost:19000` y la consola en
`localhost:19001`; `minio-init` crea el bucket `coros-fit`.

## Entornos separados

Local y producción usan clientes DCR distintos porque el `redirect_uri` registrado
difiere. No copiar `.mcp_oauth.json` ni tokens entre entornos. Cada entorno tiene su
propia base y su propia `TOKEN_ENCRYPTION_KEY`.

## Seguridad

- La API usa auth OTP; configurar `AUTH_EMAIL` y `NOPASSME_API_KEY`, y usar
  `AUTH_COOKIE_SECURE=true`. No exponer endpoints sin auth.
- No registrar tokens, OTP ni cuerpos de token en logs.
- Respaldar PostgreSQL, la clave de cifrado y el bucket de FIT por separado.
- Mantener el bucket privado y usar credenciales S3 con permisos mínimos.
- El `refresh_token` rota: no editarlo a mano en `.env`.

## Hallazgos de despliegue

Esta sección registra los problemas encontrados durante el despliegue de producción
y cómo se resolvieron, para servir de referencia en futuros proyectos.

### API devolvía 500 — tabla `auth_config` no existía

**Síntoma:** El endpoint `GET /auth/status` devolvía `500 Internal Server Error`.
El onboarding en Android mostraba "No se puede conectar con la API".

**Causa:** Las migraciones de Alembic no se habían aplicado en la base de datos de
producción. La tabla `auth_config` no existía. El contenedor de la API usaba el
`CMD` del Dockerfile (`uvicorn app.main:app`) directamente, ignorando el
`start_command` configurado en Coolify (`sh -c "alembic upgrade head && uvicorn
app.main:app --host 0.0.0.0 --port 8000"`). Reinicios del contenedor no
resolveron el problema porque Coolify no aplicó el `start_command` como se esperaba.

**Resolución:**

1. Configurar `post_deployment_command: alembic upgrade head` en el recurso
   `mamayo-api` de Coolify (con `post_deployment_command_container: mamayo-api`).
2. Hacer un nuevo deploy para que el comando se ejecute.
3. Verificar que `GET /auth/status` devolviera `200` con el JSON de estado.

**Lección:** Para proyectos con migraciones de base de datos, siempre configurar
`post_deployment_command` en Coolify en lugar de depender del `start_command`.
El `start_command` es útil como respaldo, pero no se aplica de manera confiable al
reiniciar contenedores existentes.

### Build arg `PUBLIC_API_URL` llegaba vacío al build de Docker

**Síntoma:** El archivo `build/_app/env.js` generado tenía
`PUBLIC_API_URL: ""` en lugar de `https://fitapi.carlosencalada.dev`.

**Causa:** Coolify pasaba la variable como `--build-arg 'BUILDARG_PUBLIC_API_URL'`
(sin valor) en lugar de `--build-arg 'PUBLIC_API_URL=https://fitapi.carlosencalada.dev'`.
El prefijo `BUILDARG_` en el nombre de la variable de entorno causaba un mal
manejo por parte del sistema de build args de Coolify.

**Resolución:** Crear la variable de entorno en Coolify con nombre `PUBLIC_API_URL`
(without prefijo `BUILDARG_`) y `is_buildtime=true`. Coolify expone la variable
directamente en el entorno de build, y el Dockerfile la lee con `ENV PUBLIC_API_URL=$PUBLIC_API_URL`.

**Lección:** En Coolify, para build args de Dockerfile, crear la variable de entorno
sin el prefijo `BUILDARG_`. El campo `is_buildtime=true` expone la variable en el
entorno de build; `is_runtime=false` evita que se inyecte en el contenedor runtime.

### Balanceador de Coolify no reconfiguró reglas al cambiar de dominio

**Síntoma:** Tras asignar `fit.carlosencalada.dev` al recurso `mamayo-web-runtime`
(reconstruido con Dockerfile + nginx.conf), las rutas `/login` y `/activities`
devolvían 404/503 aunque el contenedor respondía 200 en el dominio temporal.

**Causa:** Coolify no reconfiguró las reglas de Traefik para el nuevo dominio
cuando el dominio se movió entre recursos con build packs diferentes (static →
dockerfile). El balanceador adelantaba las reglas del recurso anterior.

**Resolución:**

1. Asignar el dominio con `force_domain_override=true` directamente al recurso
   destino vía API de Coolify.
2. Cambiar el `build_pack` del recurso a `dockerfile` y hacer un deploy forzado
   para reconstruir con el Dockerfile y nginx.conf válidos.
3. Verificar que el contenedor usara nginx 1.27.5 (nuestra imagen) y no nginx
   1.31.10 (imagen static pack).

**Lección:** Al mover un dominio entre recursos en Coolify, asignar el dominio con
`force_domain_override=true` vía API y reconstruir el recurso destino con el
Dockerfile correcto. No confiar en que el balanceador reconfigura automáticamente.

### Recursos duplicados tras clones de prueba

**Síntoma:** Varios recursos con nombre `mamayo-app` coexistiendo, algunos con
estado `exited:unhealthy`.

**Resolución:** Identificar el recurso correcto (build_pack: dockerfile, nginx 1.27.5,
FQDN `fit.carlosencalada.dev`) y eliminar los recursos clonados y el recurso
anterior `mamayo-web-runtime` con `coolify app delete --force`.

**Lección:** Al hacer clones de prueba para validar un deploy, eliminar los recursos
temporalmente creados antes de considerar el despliegue completo.

### Resumen de configuración de la API en Coolify

| Campo | Valor |
|---|---|
| `build_pack` | `dockerfile` |
| `base_directory` | `/apps/api` |
| `start_command` | `sh -c "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"` |
| `post_deployment_command` | `alembic upgrade head` |
| `post_deployment_command_container` | `mamayo-api` |
| `install_command` | *(no configurado)* |
| `build_command` | *(no configurado)* |
| Dockerfile CMD | `["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]` |
