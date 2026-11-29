# Tasks

## 1. Scaffold de la API

- [ ] 1.1 Crear `apps/api/` con FastAPI, `pyproject.toml`, estructura `app/` y endpoint `GET /health`; verificar con `uv run pytest` y una petición local a `/health`.
- [ ] 1.2 Agregar `Dockerfile` y `docker-compose.yml` con `db` (PostgreSQL 18 + pgvector) y `api`; verificar con `docker compose up -d db api` y `curl localhost:8000/health`.
- [ ] 1.3 Implementar configuración con `pydantic-settings` para `DATABASE_URL`, `COROS_MCP_URL`, `COROS_CALLBACK_URL`, `APP_BASE_URL`, `TOKEN_ENCRYPTION_KEY` y `CORS_ORIGINS`; verificar que faltar una variable requerida impide el arranque con un test.
- [ ] 1.4 Crear `.env.example` con el callback local y el de producción documentados; verificar que `docker compose config` resuelva sin secretos reales.

## 2. Persistencia y migraciones

- [ ] 2.1 Modelar `coros_oauth_state` (state, code_verifier, expires_at, used_at) y `coros_connection` (cliente, tokens cifrados, expires_at, needs_reauth, timestamps) con SQLAlchemy 2; verificar que los modelos importen y que las tablas tengan las columnas esperadas.
- [ ] 2.2 Inicializar Alembic y crear la migración inicial; verificar `alembic upgrade head` y `alembic downgrade base` contra PostgreSQL en Docker.
- [ ] 2.3 Implementar el repositorio de conexión única y el almacén de estados de un solo uso; verificar con tests de creación, reemplazo, expiración y consumo.

## 3. Servicio OAuth de COROS

- [ ] 3.1 Implementar descubrimiento de metadatos y DCR con httpx, reutilizando la lógica validada; verificar con `httpx.MockTransport` los casos DCR, metadatos ausentes y error HTTP.
- [ ] 3.2 Implementar generación de PKCE `S256` y `state` con vencimiento; verificar con tests de challenge, state único y expiración.
- [ ] 3.3 Implementar intercambio de código y persistencia cifrada de tokens y cliente con Fernet; verificar que la base no contenga tokens en claro y que el descifrado funcione tras reiniciar.
- [ ] 3.4 Implementar renovación con rotación del `refresh_token` y actualización atómica de la conexión; verificar con tests de éxito, rotación y refresh rechazado.

## 4. Endpoints de integración

- [ ] 4.1 Implementar `GET /integrations/coros/authorize` con redirección a COROS y `redirect_uri` configurado; verificar con un test que el `state` quede guardado y que la URL incluya PKCE.
- [ ] 4.2 Implementar `GET /integrations/coros/callback` con validación de state, intercambio y redirect a `APP_BASE_URL`; verificar los casos éxito, state inválido y error de COROS.
- [ ] 4.3 Implementar `GET /integrations/coros/status` con `connected`, `needs_reauth`, `expires_at` y `account_label`; verificar que no exponga tokens ni secretos.
- [ ] 4.4 Implementar `DELETE /integrations/coros` idempotente que borre tokens y cliente; verificar dos llamadas consecutivas y que los datos deportivos no se toquen.

## 5. Ciclo de vida y seguridad

- [ ] 5.1 Implementar `ensure_valid_token()` con margen de 60 segundos y refresco previo al uso; verificar con tests de token vigente, por vencer y vencido.
- [ ] 5.2 Marcar `needs_reauth` cuando el refresh falla y evitar reintentos en bucle; verificar el estado y que no se filtren tokens en logs.
- [ ] 5.3 Redactar tokens y secretos en logs y respuestas de error; verificar con tests que ningún valor sensible aparezca en la salida.

## 6. Configuración de producción y documentación

- [ ] 6.1 Documentar subdominios y callback: `app.carlosencalada.dev`, `api.carlosencalada.dev` y `https://api.carlosencalada.dev/integrations/coros/callback`; verificar que `README.md` y `docs/` usen la URL correcta.
- [ ] 6.2 Documentar variables, migraciones y orden de despliegue en Coolify; verificar que los comandos coincidan con `docker-compose.yml` y el `Dockerfile`.
- [ ] 6.3 Actualizar la sección COROS del `README.md` con el nuevo flujo de conexión y el estado esperado; verificar que los enlaces relativos resuelvan.

## 7. Verificación final

- [ ] 7.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 7.2 Levantar `docker compose up -d db api`, correr `alembic upgrade head` y verificar `/health` y `/integrations/coros/status` sin conexión.
- [ ] 7.3 Ejecutar `openspec validate implement-coros-oauth --strict` y verificar que el cambio es válido.
- [ ] 7.4 Probar el flujo OAuth local en el navegador y verificar que el callback deja `connected: true` y que un reinicio conserva la conexión.

## Workflow follow-up

- Archivar el cambio después de revisar la conexión local y el despliegue de producción.
- El siguiente cambio implementa el adaptador de datos y la sincronización manual.
