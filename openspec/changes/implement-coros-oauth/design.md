# Design

## Context

Ver `proposal.md` para la motivación y `specs/integrations/coros-mcp/spec.md` para el contrato. La validación dejó una sonda CLI con la lógica OAuth probada, pero no existe `apps/api`. El callback de producción será `https://api.carlosencalada.dev/integrations/coros/callback`; el dominio permite separar `app.` y `api.`.

## Goals / Non-Goals

**Goals:**

- Tener una API mínima ejecutable en local y producción que complete el OAuth de COROS.
- Persistir la conexión de forma cifrada y sobrevivir reinicios.
- Renovar y rotar tokens sin intervención manual.
- Exponer estado y desconexión para que la PWA pueda operar la integración.

**Non-Goals:**

- Sincronizar actividades, salud o entrenamientos.
- Implementar dashboard, PWA o autenticación multiusuario.
- Crear el adaptador `SportsDataSource` completo; esta capa solo deja la conexión lista.
- Almacenar audio o integrar S3.

## Decisions

### Scaffold mínimo de `apps/api`

Se crea FastAPI + SQLAlchemy 2 + Alembic + PostgreSQL, con `docker-compose.yml` para `db` y `api`. Es el mínimo para recibir un callback HTTPS y persistir tokens. Alternativa descartada: implementar el OAuth dentro de la sonda, que no tiene servidor público ni persistencia adecuada.

### OAuth implementado con httpx, no con el proveedor del SDK

El `OAuthClientProvider` del SDK MCP está pensado para un proceso CLI que abre el navegador y espera un callback en memoria. En una API web el flujo se parte en dos requests y puede correr con varios workers. Se implementa un `CorosOAuthService` con httpx para descubrimiento, DCR, PKCE, intercambio y refresh, reutilizando la lógica ya validada. El SDK `mcp<2` queda para las llamadas MCP posteriores. Alternativas descartadas: el proveedor del SDK (estado en memoria, no multi-request) y Authlib (dependencia extra sin necesidad).

### State y PKCE en PostgreSQL

El endpoint de autorización genera `state`, `code_verifier` y `expires_at`, y los guarda en una tabla de estados de corta vida. El callback consume el estado una sola vez, valida el vencimiento y elimina la fila. Esto funciona con varios workers y sobrevive reinicios. Alternativa descartada: cookie firmada, que complica el flujo entre `api.` y `app.`.

### Conexión única y tokens cifrados

Una tabla singleton `coros_connection` guarda cliente DCR, tokens cifrados, `expires_at`, `needs_reauth` y timestamps. El cifrado usa Fernet con `TOKEN_ENCRYPTION_KEY`; la clave vive en `.env`/Coolify. El `refresh_token` rota, por eso no puede vivir solo en `.env`: la aplicación necesita reescribirlo. Alternativa descartada: `.env` para todo, que obligaría a editar el archivo en cada renovación.

### Renovación antes del uso

`ensure_valid_token()` revisa el vencimiento con un margen de 60 segundos, renueva si hace falta y actualiza la fila de forma atómica. Si COROS rechaza el refresh, marca `needs_reauth` y deja de reintentar. Las llamadas MCP posteriores consumirán este método.

### Endpoints

- `GET /health`: disponibilidad de la API.
- `GET /integrations/coros/authorize`: inicia el flujo y redirige a COROS.
- `GET /integrations/coros/callback`: valida el state, intercambia el código y redirige a `APP_BASE_URL`.
- `GET /integrations/coros/status`: devuelve `connected`, `needs_reauth`, `expires_at`, `account_label`.
- `DELETE /integrations/coros`: borra la conexión de forma idempotente.

Los redirects de éxito/error usan solo códigos (`coros=connected`, `coros=error&reason=state`) y nunca tokens.

### Configuración y entornos

`pydantic-settings` valida al arrancar: `DATABASE_URL`, `COROS_MCP_URL`, `COROS_CALLBACK_URL`, `APP_BASE_URL`, `TOKEN_ENCRYPTION_KEY` y `CORS_ORIGINS`. Producción usa el callback de `api.carlosencalada.dev`; local usa `localhost:8000`. Cada entorno tiene su propia base y su propio cliente DCR, porque el `redirect_uri` registrado difiere.

### Pruebas

Tests unitarios para PKCE, cifrado, configuración, validación de state y rotación; tests de endpoints con `httpx.MockTransport` para COROS y una base SQLite en memoria; smoke test de migraciones contra PostgreSQL en Docker. No se hacen llamadas reales a COROS en la suite.

## Risks / Trade-offs

- **API sin autenticación en esta etapa** → despliegue detrás de Coolify, CORS restringido, state de corta vida y auth en un cambio posterior.
- **Endpoints públicos de conexión** → limitar `APP_BASE_URL` a una allowlist y no exponer tokens; evaluar un token administrativo si el riesgo crece.
- **Rotación concurrente del refresh token** → actualización atómica con bloqueo de fila y una sola conexión.
- **Cliente DCR distinto por entorno** → bases separadas y no copiar tokens entre local y producción.
- **Pérdida de `TOKEN_ENCRYPTION_KEY`** → la conexión deja de poder descifrarse; documentar respaldo seguro de la clave.
- **Dependencia del formato de metadatos de COROS** → conservar la respuesta cruda y tests con fixtures.
- **Sin sincronización todavía** → el valor visible llega en el cambio siguiente; este solo habilita la conexión.

## Migration Plan

1. Crear `apps/api` y las tablas `coros_oauth_state` y `coros_connection` con Alembic.
2. Configurar `DATABASE_URL` y `TOKEN_ENCRYPTION_KEY` en local y Coolify.
3. Registrar el callback de producción en COROS mediante DCR al primer uso.
4. Rollback: eliminar la API y ejecutar `alembic downgrade base`; no hay datos deportivos que migrar.

## Open Questions

- Etiqueta de cuenta: usar el host del issuer/región hasta que el cambio de sincronización pueda consultar `queryUserInfo`.
- Estrategia de rotación de `TOKEN_ENCRYPTION_KEY`: se puede posponer; la versión inicial usa una clave única.
