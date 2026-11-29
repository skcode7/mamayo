# Mamayo API

FastAPI que expone el ciclo OAuth de COROS y persiste la conexión cifrada en
PostgreSQL.

## Desarrollo

```bash
cd apps/api
uv sync
uv run pytest
```

La API se levanta desde la raíz con Docker Compose:

```bash
docker compose up -d --build db api
curl http://localhost:8000/health
```

## Endpoints

| Método | Ruta | Uso |
|---|---|---|
| GET | `/health` | Estado de la API |
| GET | `/integrations/coros/authorize` | Inicia OAuth y redirige a COROS |
| GET | `/integrations/coros/callback` | Recibe el código y guarda la conexión |
| GET | `/integrations/coros/status` | Estado de la conexión |
| DELETE | `/integrations/coros` | Desconecta y borra tokens |

## Variables

Ver `.env.example` en la raíz. `TOKEN_ENCRYPTION_KEY` debe ser una clave Fernet
válida; sin ella la API no arranca.
