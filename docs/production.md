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
`GET /integrations/coros/changelog/status`. Ver [`docs/changelog.md`](changelog.md).

## Almacenamiento de FIT

Los archivos se guardan en S3 con la clave `coros/fit/{sport_type}/{external_id}.fit`.
En producción se usa un bucket privado de Backblaze; la API genera URLs firmadas de
300 segundos para descargarlos.

- Crear un bucket privado y una application key con permisos de lectura/escritura.
- Configurar `S3_ENDPOINT` y `S3_PUBLIC_ENDPOINT` con el endpoint de Backblaze.
- No habilitar acceso público al bucket.
- `S3_AUTO_CREATE_BUCKET=false`; el bucket se crea una sola vez desde la consola.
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
