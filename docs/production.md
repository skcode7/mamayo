# Despliegue de producción

**Dominios:** `app.carlosencalada.dev` (PWA) y `api.carlosencalada.dev` (API).
**Callback OAuth:** `https://api.carlosencalada.dev/integrations/coros/callback`.

## Coolify

1. Registrar el VPS como servidor en Coolify Cloud.
2. Crear dos subdominios DNS: `app` y `api`.
3. Crear el recurso `api` desde el Dockerfile con base directory `apps/api`.
4. Exponer el puerto `8000` y asignar `api.carlosencalada.dev`.
5. Configurar las variables de entorno del recurso.
6. Ejecutar `alembic upgrade head` como comando de pre-despliegue o al arrancar.

PostgreSQL necesita la imagen con `pgvector` (`pgvector/pgvector:pg18`). Si Coolify
no permite fijar la imagen en su recurso de base de datos, usar un servicio Compose.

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
OAuth.

## Entornos separados

Local y producción usan clientes DCR distintos porque el `redirect_uri` registrado
difiere. No copiar `.mcp_oauth.json` ni tokens entre entornos. Cada entorno tiene su
propia base y su propia `TOKEN_ENCRYPTION_KEY`.

## Seguridad

- La API todavía no tiene autenticación de usuario; mantener los endpoints detrás de
  Coolify y no exponerlos sin necesidad.
- No registrar tokens ni cuerpos de token en logs.
- Respaldar PostgreSQL y la clave de cifrado por separado.
- El `refresh_token` rota: no editarlo a mano en `.env`.
