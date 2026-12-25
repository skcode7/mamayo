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
| GET | `/auth/status` | Estado de sesión y bootstrap |
| POST | `/auth/setup` | Configura el email del dueño |
| POST | `/auth/request-code` | Envía un OTP |
| POST | `/auth/verify` | Valida el OTP y crea sesión |
| GET | `/auth/session` | Sesión actual |
| POST | `/auth/logout` | Revoca la sesión |
| GET/PATCH | `/profile` | Perfil y edición |
| POST | `/profile/onboarding` | Guarda el onboarding |
| POST | `/profile/import-coros` | Consulta perfil y fitness de COROS sin guardar |
| POST | `/profile/apply-import` | Aplica campos aceptados del borrador |
| GET/POST | `/profile/weight` | Historial y registro de peso con bioimpedancia |
| GET | `/profile/health` | Historial paginado de sueño, HRV y FC |
| GET | `/profile/history` | Historial de peso, fitness y salud |
| GET | `/integrations/coros/authorize` | Inicia OAuth y redirige a COROS |
| GET | `/integrations/coros/callback` | Recibe el código y guarda la conexión |
| GET | `/integrations/coros/status` | Estado de la conexión |
| DELETE | `/integrations/coros` | Desconecta y borra tokens |
| POST | `/integrations/coros/sync?days=7` | Importa actividades y descarga FIT |
| POST | `/sync/manual?days=5` | Sincroniza actividades, salud y planes; 5 días por defecto |
| POST | `/integrations/coros/sync/health?days=7` | Importa salud, sueño, HRV, FC y estrés |
| GET | `/activities` | Historial paginado |
| GET/PATCH/DELETE | `/activities/{id}` | Detalle, edición y borrado lógico |
| GET/POST | `/activities/{id}/notes` | Notas de texto con tipo |
| PATCH/DELETE | `/activities/{id}/notes/{note_id}` | Edición y borrado de nota |
| GET | `/activities/{id}/exercises` | Ejercicios de la sesión y su retroalimentación |
| GET/PUT | `/activities/{id}/exercise-feedback/{exercise_key}` | Retroalimentación por ejercicio |
| GET/POST | `/activities/{id}/analysis` | Último análisis y generación con retroalimentación |
| GET/POST | `/ai/models` | Configuración de proveedores/modelos |
| PATCH | `/ai/models/{id}` | Cambiar modelo, estado o default |
| GET | `/activities/{id}/fit` | URL firmada del FIT |
| GET | `/activities/{id}/fit-metrics` | Resumen, laps, sets y splits agregados |
| GET | `/health/daily` | Salud diaria normalizada |
| GET | `/health/hrv` | HRV diario |
| POST | `/integrations/coros/sync/plans?from=&to=` | Importa planes y calendario |
| GET | `/training-plans` | Biblioteca de planes |
| GET | `/training-schedule` | Sesiones agendadas |
| POST/GET | `/competitions` | Alta y listado de competencias |
| POST | `/competitions/import` | Importación CSV |
| POST | `/competitions/{id}/link` | Vincula una actividad |
| POST | `/integrations/coros/changelog/check` | Ejecuta el chequeo del changelog del MCP |
| GET | `/integrations/coros/changelog/events` | Eventos de cambio detectados |
| GET | `/integrations/coros/changelog/status` | Estado de cada fuente vigilada |
| GET | `/dashboard/summary` | Resumen agregado del periodo |
| GET | `/goals/weekly-running` | Objetivo semanal y progreso |
| PUT | `/goals/weekly-running` | Define o cambia el objetivo semanal |

## Variables

Ver `.env.example` en la raíz. `TOKEN_ENCRYPTION_KEY` debe ser una clave Fernet
válida; sin ella la API no arranca. Los FIT usan `S3_ENDPOINT`, `S3_BUCKET`,
`S3_ACCESS_KEY`, `S3_SECRET_KEY` y `S3_REGION`; en local apuntan a MinIO.

## Métricas FIT y detalle de COROS

El sync descarga el FIT, lo parsea con `fitdecode` y guarda un resumen agregado,
laps, sets y splits en `activity_fit_metrics`. No guarda la serie de registros por
segundo. También consulta `queryActivitySummary` para esfuerzo percibido, carga, TE,
foco y performance, y lo guarda en `activities.coros_detail`.

Backfill manual:

```bash
uv run python scripts/parse_fit_metrics.py --limit 50
uv run python scripts/fetch_activity_details.py --limit 10

# Reparsear todo
uv run python scripts/parse_fit_metrics.py --force
uv run python scripts/fetch_activity_details.py --force
```

Ver [`docs/fit-metrics.md`](../../docs/fit-metrics.md).
