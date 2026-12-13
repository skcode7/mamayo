# Mamayo

> **Motivación:** Poder controlar mi progreso, analizar métricas y generar planes personalizados en una plataforma propia.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SvelteKit](https://img.shields.io/badge/SvelteKit-FF3E00?logo=svelte&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%2018-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![PWA](https://img.shields.io/badge/PWA-5A0FC8?logo=pwa&logoColor=white)

Plataforma personal de inteligencia deportiva y bienestar: una PWA que centraliza
entrenamiento, recuperación, nutrición y registro multimodal (texto y audio), con
un coach de IA que analiza el historial y propone planes personalizados.

Running es la disciplina principal; el entrenamiento de fuerza es de primera clase.
El objetivo no es reemplazar COROS, sino construir una capa propia de datos,
análisis y decisiones.

## Estado del proyecto

> [!IMPORTANT]
> **Versión 1.0.0**: estable para uso personal diario. Incluye perfil, COROS,
> sincronización manual, historial, Inicio, salud, planes, competencias, objetivo
> semanal, detalle de sesión, análisis con IA y sugerencia de workout aprobable.

La versión 1.0 deja fuera la escritura de workouts en COROS, el alta manual de
actividades, el cumplimiento planificado vs ejecutado, el diario de audio, la nutrición,
el catálogo de fuerza y el coach diario. Se incorporan en versiones posteriores sin
romper la base actual.

La definición funcional y técnica vive en `info/` (local, fuera de Git). Este README
resume lo necesario para entender y arrancar el proyecto.

## Arquitectura

```mermaid
flowchart LR
  subgraph Cliente["PWA SvelteKit · Android"]
    UI["UI + Dexie (IndexedDB)"]
    SW["Service Worker · cola offline"]
  end

  subgraph VPS["VPS · Coolify"]
    API["FastAPI"]
    WORKER["Worker Procrastinate"]
    DB[("PostgreSQL 18 + pgvector")]
  end

  S3[("S3 · audio")]
  IA["Proveedores de IA"]
  COROS["COROS MCP"]

  UI -->|"REST / OpenAPI"| API
  SW -->|"reintentos idempotentes"| API
  API --> DB
  API --> S3
  WORKER --> DB
  WORKER --> IA
  WORKER --> COROS
```

- **PWA:** SvelteKit en modo SPA, instalable en Android. Toda escritura va primero
  a IndexedDB y se sincroniza cuando hay red.
- **API:** dominio, cálculos y reglas de negocio. OpenAPI es el contrato con el frontend.
- **Worker:** sincronización con COROS, transcripción y procesamiento de IA.
- **PostgreSQL:** datos, cola de tareas y embeddings (`pgvector`).
- **S3:** audios e imágenes. En la base solo metadatos y referencias.
- **IA:** capa propia multi-proveedor; ningún formato de proveedor se filtra al dominio.

## Stack

| Área | Tecnología |
|---|---|
| Backend | FastAPI, Pydantic v2, SQLAlchemy 2, Alembic |
| Lenguaje / paquetes | Python 3.15+ con `uv` |
| Base de datos | PostgreSQL 18 + `pgvector` |
| Cola de tareas | Procrastinate (sobre PostgreSQL, sin Redis) |
| Frontend | Svelte 5 + SvelteKit 2 (`ssr = false`), `adapter-static` |
| UI | Tailwind CSS + Bits UI |
| PWA / offline | `vite-plugin-pwa` (Workbox) + Dexie |
| Paquetes frontend | `pnpm` |
| Audio | WebM/Opus (`MediaRecorder`) |
| IA | LiteLLM o PydanticAI tras interfaz propia; OpenRouter como proveedor inicial |
| Archivos FIT | `fitdecode` |
| Push | `pywebpush` (VAPID) |
| Local | Docker Compose (PostgreSQL, MinIO, API, worker) |
| Producción | VPS propio + Coolify Cloud; audio en Backblaze |

## Estructura del repositorio

```text
.
├── apps/
│   ├── api/                  # FastAPI + worker (misma imagen, distinto comando)
│   │   ├── app/
│   │   ├── migrations/
│   │   ├── scripts/
│   │   ├── pyproject.toml
│   │   └── Dockerfile
│   └── web/                  # SvelteKit PWA
│       ├── src/
│       ├── static/
│       └── package.json
├── tools/
│   └── coros-mcp-probe/      # sonda OAuth/MCP; no se despliega
├── openspec/                 # specs y cambios
├── docker-compose.yml
├── .env.example
├── README.md
└── AGENTS.md
```

## Puesta en marcha local

### Requisitos

- Docker con Compose v2.
- [`uv`](https://docs.astral.sh/uv/) para el backend.
- Node.js LTS + `pnpm` (`corepack enable`) para el frontend.
- Opcional: Android real para probar instalación, audio offline y push.

### 1. Clonar y configurar variables

```bash
git clone <url-del-repo> mamayo
cd mamayo
cp .env.example .env
```

Variables principales:

| Variable | Uso |
|---|---|
| `DATABASE_URL` | Conexión de PostgreSQL |
| `COROS_MCP_URL` | URL del MCP según la región de la cuenta COROS |
| `COROS_CALLBACK_URL` | Callback local o HTTPS de producción |
| `APP_BASE_URL` | URL de la PWA a la que vuelve el OAuth |
| `TOKEN_ENCRYPTION_KEY` | Clave Fernet para cifrar tokens en PostgreSQL |
| `CORS_ORIGINS` | Orígenes permitidos, separados por coma |
| `S3_*` | Endpoint, bucket y credenciales para los FIT |
| `OPENROUTER_API_KEY` | Clave para el análisis con IA vía OpenRouter |
| `OPENROUTER_*` | URL base, nombre de app y sitio de OpenRouter |
| `AUTH_EMAIL` | Email del dueño; desactiva el bootstrap |
| `AUTH_SETUP_TOKEN` | Token del primer acceso si no hay `AUTH_EMAIL` |
| `AUTH_SESSION_DAYS` | Duración de la sesión; por defecto 30 |
| `AUTH_COOKIE_SECURE` | Cookie Secure; `true` en producción |
| `NOPASSME_API_KEY` | Clave de NoPass.me |
| `NOPASSME_API_URL` | URL de NoPass; por defecto `https://api.nopass.me/v1` |
| `PUBLIC_API_URL` | URL de la API que consume la PWA (`apps/web/.env`) |

### 2. Levantar PostgreSQL, MinIO y la API

```bash
docker compose up -d --build
```

- PostgreSQL: `localhost:55432` (`app` / `app` / `training`).
- MinIO: `http://localhost:19000`, consola `http://localhost:19001`.
- API: `http://localhost:8000`.
- OpenAPI: `http://localhost:8000/docs`.
- La API ejecuta `alembic upgrade head` al arrancar. Para correrlo a mano:
  `docker compose exec api alembic upgrade head`.
- `minio-init` crea el bucket `coros-fit` antes de arrancar la API.

### 3. Verificar

```bash
curl http://localhost:8000/health
curl http://localhost:8000/integrations/coros/status
curl http://localhost:8000/activities
```

### 4. Frontend

```bash
cd apps/web
pnpm install
pnpm dev
```

- PWA: `http://localhost:5173`.
- Requiere la API en `http://localhost:8000` o `PUBLIC_API_URL` configurada en
  `apps/web/.env`.
- `pnpm check` valida tipos y componentes; `pnpm build` genera el sitio estático.
- Detalle en [`docs/web.md`](docs/web.md).

### 5. Tests

```bash
cd apps/api
uv sync
uv run pytest
```

## COROS: acceso validado

El acceso al MCP de COROS ya está validado (2026-11-29): registro dinámico (DCR),
PKCE `S256`, renovación con rotación de `refresh_token`, 34 herramientas y lectura de
actividades, salud, sueño/HRV, fitness y archivos FIT. El detalle y las decisiones
están en [`docs/coros-mcp-validation.md`](docs/coros-mcp-validation.md).

### Conexión desde la API

La API expone el ciclo OAuth de producción:

| Endpoint | Uso |
|---|---|
| `GET /auth/status` | Estado de sesión y bootstrap |
| `POST /auth/setup` | Configura el email del dueño y envía OTP |
| `POST /auth/request-code` | Envía un OTP al email configurado |
| `POST /auth/verify` | Valida el OTP y crea la sesión |
| `GET /auth/session` | Sesión actual y vencimiento |
| `POST /auth/logout` | Revoca la sesión |
| `GET /integrations/coros/authorize` | Inicia el login y redirige a COROS |
| `GET /integrations/coros/callback` | Recibe el código y guarda la conexión |
| `GET /integrations/coros/status` | Indica `connected`, `needs_reauth` y vencimiento |
| `DELETE /integrations/coros` | Desconecta y borra tokens y cliente |
| `POST /integrations/coros/sync?days=7` | Importa actividades y descarga FIT |
| `POST /sync/manual?days=5` | Sincroniza actividades, salud y planes; 5 días por defecto |
| `POST /integrations/coros/sync/health?days=7` | Importa salud, sueño, HRV, FC, estrés y recuperación |
| `GET /activities` | Historial paginado de actividades |
| `GET/PATCH/DELETE /activities/{id}` | Detalle, edición y borrado lógico |
| `GET/POST /activities/{id}/notes` | Notas de texto con tipo (intención o retroalimentación) |
| `PATCH/DELETE /activities/{id}/notes/{note_id}` | Editar o borrar una nota |
| `GET /activities/{id}/exercises` | Ejercicios de fuerza y su retroalimentación |
| `GET/PUT /activities/{id}/exercise-feedback/{exercise_key}` | Retroalimentación por ejercicio |
| `GET/POST /activities/{id}/analysis` | Último análisis y generación con retroalimentación |
| `GET/POST` | `/ai/models` | Configuración de proveedores y modelos |
| `PATCH` | `/ai/models/{id}` | Cambiar modelo, estado o default |
| `GET /activities/{id}/fit` | URL firmada temporal del FIT |
| `GET /activities/{id}/fit-metrics` | Resumen, laps, sets y splits agregados |
| `GET /health/daily` | Salud diaria normalizada |
| `GET /health/hrv` | HRV diario y evaluación |
| `POST /integrations/coros/sync/plans?from=&to=` | Importa planes y calendario |
| `GET /training-plans` | Biblioteca de planes |
| `GET /training-schedule` | Sesiones agendadas |
| `POST /competitions` | Registra una competencia |
| `GET /competitions` | Historial de competencias |
| `POST /competitions/import` | Importa resultados desde CSV |
| `POST /competitions/{id}/link` | Vincula una actividad |
| `POST /integrations/coros/changelog/check` | Ejecuta el chequeo del changelog del MCP |
| `GET /integrations/coros/changelog/events` | Eventos de cambio detectados |
| `GET /integrations/coros/changelog/status` | Estado de cada fuente vigilada |
| `GET /dashboard/summary` | Resumen agregado del periodo |
| `GET /goals/weekly-running` | Objetivo semanal de running y progreso |
| `PUT /goals/weekly-running` | Define o cambia el objetivo semanal |

La sincronización manual usa 5 días de lookback para actividades y salud; la primera
carga del onboarding usa los días elegidos (20 por defecto). Planes mantiene el rango
de hoy a +14 días.

La sincronización de actividades guarda el payload crudo de COROS y los FIT en S3
(`coros/fit/{sport_type}/{external_id}.fit`). También parsea el FIT en métricas
agregadas y consulta `getActivityDetail` para esfuerzo percibido, carga y TE. La cuota
de COROS es de 50 archivos por 24 horas; si se agota, las actividades se conservan y
el FIT queda pendiente. Ver [`docs/fit-metrics.md`](docs/fit-metrics.md).

```bash
curl -X POST "http://localhost:8000/sync/manual?days=5"
curl -X POST "http://localhost:8000/integrations/coros/sync?days=7"
curl "http://localhost:8000/activities?limit=20"
curl "http://localhost:8000/activities/1/fit"
curl -X POST "http://localhost:8000/integrations/coros/sync/health?days=7"
curl "http://localhost:8000/health/daily?limit=20"
curl -X POST "http://localhost:8000/integrations/coros/sync/plans?from=2026-11-23&to=2026-12-20"
curl "http://localhost:8000/training-plans"
curl "http://localhost:8000/training-schedule?from=2026-11-23&to=2026-12-20"
curl "http://localhost:8000/competitions"
curl -X POST "http://localhost:8000/competitions/import" -F "file=@competencias.csv"
curl -X POST "http://localhost:8000/integrations/coros/changelog/check"
curl "http://localhost:8000/integrations/coros/changelog/events"
curl "http://localhost:8000/dashboard/summary?days=28"
curl "http://localhost:8000/goals/weekly-running"
curl -X PUT "http://localhost:8000/goals/weekly-running" \
  -H "Content-Type: application/json" \
  -d '{"target_distance_meters":40000}'
```

Para omitir el FIT en una sincronización: `?days=7&include_fit=false`.

La sincronización de salud divide los rangos en ventanas de 7 días para las
herramientas que lo exigen y conserva las series crudas. No es información médica ni
un diagnóstico; ver [`docs/health.md`](docs/health.md).

La sincronización de planes es de solo lectura: importa biblioteca, calendario y
detalle de planes activos, pero no crea ni modifica nada en COROS. Ver
[`docs/plans.md`](docs/plans.md).

El watcher del changelog consulta el repositorio oficial del MCP una vez al día,
guarda snapshots y crea eventos solo cuando el contenido cambia. Es informativo: no
modifica la integración. Ver [`docs/coros-changelog-watch.md`](docs/coros-changelog-watch.md).

El dashboard entrega en una sola respuesta los agregados de actividades, salud, plan,
próximas sesiones y competencias recientes. Es de solo lectura y no incluye métricas
de carga avanzadas. Ver [`docs/dashboard.md`](docs/dashboard.md).

La PWA muestra ese resumen en dos grupos de métricas, enlaza al dashboard y al
calendario de COROS, e incluye `/activities` y `/competitions` con tablas paginadas
e infinite scrolling. Las actividades migradas se pueden editar y eliminar de forma
lógica; la sincronización respeta ambos cambios. También se pueden guardar notas de
texto y generar un análisis con IA usando OpenRouter. Sobre las tarjetas muestra el
objetivo semanal de running con progreso y resultado de la semana anterior. Ver
[`docs/web.md`](docs/web.md), [`docs/activity-notes.md`](docs/activity-notes.md) y
[`docs/ai.md`](docs/ai.md).

En producción:

```env
COROS_CALLBACK_URL=https://api.carlosencalada.dev/integrations/coros/callback
APP_BASE_URL=https://app.carlosencalada.dev
CORS_ORIGINS=https://app.carlosencalada.dev
```

Los tokens se cifran en PostgreSQL con `TOKEN_ENCRYPTION_KEY`. El `refresh_token`
rota en cada renovación y se persiste; no se guarda en `.env`. Para conectar, abrir
`/integrations/coros/authorize` desde la PWA o el navegador.

### Sonda de validación

La sonda vive en `tools/coros-mcp-probe/` y no forma parte de la aplicación:

```bash
cd tools/coros-mcp-probe
uv sync

export COROS_MCP_URL="https://mcpus.coros.com/mcp"   # según la región de la cuenta
uv run coros-mcp-probe discover
uv run coros-mcp-probe tools
uv run coros-mcp-probe call querySportRecords '{}'
uv run coros-mcp-probe refresh
uv run coros-mcp-probe reset
```

Las respuestas de actividades y salud son texto formateado para un LLM; las series de
actividad (`queryActivityLapData`) son JSON. El adaptador deberá parsear el texto y
conservar siempre la respuesta cruda. La escritura también se validó creando un
workout de prueba; cualquier escritura futura requiere aprobación explícita.

Los resultados se guardan en `out/` y los tokens en `.mcp_oauth.json`; ambos están
ignorados por Git.

## Roadmap

| Hito | Alcance | Resultado |
|---|---|---|
| 1 | Perfil, COROS, sync manual, historial y dashboard | Historial deportivo centralizado |
| 2 | Objetivos, competencias, planes y seguimiento | Entrenamiento gestionado desde la plataforma |
| 3 | Diario de texto/audio, transcripción, coach diario | Asistente con contexto histórico |
| 4 | Equipamiento, ejercicios, rutinas y sesiones de fuerza | Running y fuerza integrados |
| 5 | Nutrición, hidratación, fatiga y recuperación | Análisis más allá de la actividad |
| 6 | Nuevas disciplinas, fuentes e información médica | Plataforma integral |

## Convenciones de datos

- **UUIDv7 generado en el dispositivo** para que los reintentos offline no dupliquen.
- **API idempotente** por ID; la cola offline reintenta sin efectos laterales.
- **Respuesta cruda de COROS** guardada antes de normalizar (`jsonb` o bucket).
- **Historial temporal:** no sobrescribir mediciones, objetivos ni planes; versionar.
- **Separación explícita** entre dato original, dato derivado e interpretación de IA.
- **Aprobación humana** para cualquier cambio de plan propuesto por IA.
- **Binarios solo en S3;** la base guarda metadatos, claves y referencias.
- **Privacidad:** el módulo médico queda fuera del MVP, pero la separación se diseña
  desde el inicio. Nada de diagnósticos médicos.

## Flujo de trabajo

- Desglosar en tareas pequeñas y verificables; un cambio = un objetivo coherente.
- Planificar con OpenSpec: baseline en `openspec/specs/`, propuestas en
  `openspec/changes/<change>/`.
- Respetar el orden de hitos; validar COROS antes de construir el Hito 1.
- Documentación en español.
- Git local: `karlo <karlos.encalada@gmail.com>`, rama `main`; commits siguiendo
  Conventional Commits (skill enlazada en [Skills de referencia](#skills-de-referencia)).

## Skills de referencia

| Área | Enlaces |
|---|---|
| E2E | [Playwright CLI](https://github.com/microsoft/playwright-cli) |
| Frontend | [Frontend Design](https://www.skills.sh/anthropics/skills/frontend-design) |
| PWA | [PWA Development](https://www.skills.sh/alinaqi/maggy/pwa-development) |
| PostgreSQL | [Best Practices](https://www.skills.sh/mindrally/skills/postgresql-best-practices) · [Database Engineering](https://www.skills.sh/manutej/luxor-claude-marketplace/postgresql-database-engineering) · [Table Design](https://www.skills.sh/wshobson/agents/postgresql-table-design) |
| Python / FastAPI | [Design Patterns](https://www.skills.sh/wshobson/agents/python-design-patterns) · [FastAPI](https://www.skills.sh/mindrally/skills/fastapi-python) · [Modern Python](https://www.skills.sh/trailofbits/skills/modern-python) · [Python Pro](https://www.skills.sh/jeffallan/claude-skills/python-pro) · [Awesome LLM Apps](https://www.skills.sh/shubhamsaboo/awesome-llm-apps/python-expert) |
| Svelte / Tailwind | [SvelteKit Structure](https://www.skills.sh/spences10/svelte-skills-kit/sveltekit-structure) · [Svelte 5](https://www.skills.sh/ejirocodes/agent-skills/svelte5-best-practices) · [Tailwind](https://www.skills.sh/giuseppe-trisciuoglio/developer-kit/tailwind-css-patterns) |
| Marca / SVG | [Diseñador de logos SVG](.opencode/skills/svg-logo-designer/SKILL.md) |
| Git | [Conventional Commits](https://github.com/gabrielkoerich/skills/blob/main/conventional-commits/SKILL.md) |

Las skills de PostgreSQL, FastAPI, Svelte y Tailwind deben evaluarse y adaptarse
antes de adoptarlas como convención del repo. La skill de identidad visual ya
está adaptada en `.opencode/skills/svg-logo-designer/`. La marca zancada vive
versionada en `apps/web/static/brand/zancada/`; `out/identidad-visual/` es la fuente
local y no se versiona.

## Despliegue

- **Coolify Cloud** administra el VPS por SSH y el proxy con HTTPS/Let's Encrypt.
- Dos subdominios: `app.<dominio>` (PWA) y `api.<dominio>` (API).
- `api` y `worker` comparten imagen; el worker arranca con
  `procrastinate --app=app.tasks.app worker`.
- PostgreSQL necesita la imagen con `pgvector`; verificar que Coolify permita fijarla.
- `PUBLIC_API_URL` se pasa como build arg del frontend (`adapter-static`).
- Ejecutar `alembic upgrade head` antes de arrancar la API.
- Programar backups de PostgreSQL y de los audios.

## Seguridad

- `.env`, `.mcp_oauth.json`, `out/` e `info/` nunca se commitean.
- Los tokens de COROS se cifran o se manejan por variables de entorno.
- `info/` puede contener credenciales: no copiar su contenido a archivos versionados,
  logs ni respuestas.
- Los audios y las respuestas crudas son datos personales: acceso restringido y
  respaldo independiente.

## Documentación local

| Archivo | Contenido |
|---|---|
| `CHANGELOG.md` | Historial de versiones y cambios del producto |
| `info/brief_plataforma_personal_entrenamiento.md` | Definición funcional y alcance |
| `info/stack_plataforma_entrenamiento.md` | Arquitectura, stack y despliegue |
| `info/guia_prueba_mcp_coros_python.md` | Prueba de OAuth y herramientas del MCP |
| `info/skills.md` | Skills candidatas |
| `docs/coros-mcp-validation.md` | Resultados de la validación de COROS |
| `docs/health.md` | Sincronización y alcance de salud |
| `docs/plans.md` | Sincronización de planes y calendario |
| `docs/competitions.md` | Resultados oficiales e importación CSV |
| `docs/coros-changelog-watch.md` | Vigilancia del changelog del MCP de COROS |
| `docs/dashboard.md` | Resumen agregado para la pantalla principal |
| `docs/goals.md` | Objetivo semanal de running y progreso |
| `docs/activities.md` | Edición y borrado lógico de actividades |
| `docs/activity-notes.md` | Notas de texto por actividad |
| `docs/auth.md` | Autenticación OTP, sesión y bootstrap |
| `docs/profile.md` | Perfil, onboarding, peso e historial |
| `docs/fit-metrics.md` | Métricas FIT, detalle de COROS y prompt por deporte |
| `docs/ai.md` | Proveedores, modelos y análisis con IA |
| `docs/web.md` | PWA, dashboard y desarrollo del frontend |
| `docs/production.md` | Despliegue en Coolify y variables de producción |
| `tools/coros-mcp-probe/README.md` | Uso de la sonda de COROS |
| `AGENTS.md` | Convenciones para agentes |
