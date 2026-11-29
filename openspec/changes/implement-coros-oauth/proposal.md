# Proposal

## Why

La validación local confirmó que COROS acepta DCR, PKCE `S256`, refresh con rotación y lectura de datos. Falta llevar ese flujo a la aplicación real: hoy solo existe la sonda y no hay API, callback HTTPS ni persistencia de tokens. Sin esta capa, el Hito 1 no puede sincronizar actividades ni mantener la conexión entre reinicios.

## What Changes

- Crear el esqueleto mínimo de `apps/api` con FastAPI, configuración por entorno, PostgreSQL y Alembic, más el `docker-compose.yml` local.
- Implementar el ciclo OAuth de producción: inicio de autorización, callback HTTPS, intercambio de código con PKCE y validación de `state`.
- Registrar el cliente con DCR y persistir su información junto con los tokens.
- Cifrar los tokens en PostgreSQL con `TOKEN_ENCRYPTION_KEY`; guardar la rotación del `refresh_token` en cada renovación.
- Renovar la sesión antes de usarla y marcar la conexión como “requiere reconexión” si el refresh falla.
- Exponer el estado de la conexión y una operación de desconexión que borre tokens y cliente.
- Usar `https://api.carlosencalada.dev/integrations/coros/callback` en producción y permitir un callback local para desarrollo.
- No se implementa todavía la sincronización de actividades, el dashboard ni autenticación multiusuario.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `integrations/coros-mcp`: se agregan los requisitos de OAuth de producción, persistencia cifrada, rotación, estado y desconexión.

## Impact

- Nuevo scaffold en `apps/api/`: FastAPI, SQLAlchemy 2, Alembic, `pyproject.toml` y `Dockerfile`.
- Nuevo `docker-compose.yml` local con PostgreSQL 18 + `pgvector` y la API; MinIO queda para el cambio de audio.
- Nueva migración para la conexión de COROS y sus tokens cifrados.
- Nuevas variables de entorno: `DATABASE_URL`, `COROS_MCP_URL`, `COROS_CALLBACK_URL`, `TOKEN_ENCRYPTION_KEY`, `APP_BASE_URL`.
- Dependencias nuevas: FastAPI, Uvicorn, SQLAlchemy, Alembic, psycopg, cryptography, `mcp<2` y httpx.
- Dependencia externa: callback público en `api.carlosencalada.dev` y registro DCR de COROS.
- No hay cambios en `apps/web` ni en el modelo de actividades.
