# Historial de cambios

Todos los cambios relevantes de Mamayo se documentan aquí. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.1/) y el versionado
[SemVer](https://semver.org/lang/es/). Mientras el producto no llegue a una versión
estable, se usa `0.x`.

El historial es curado: resume lo que cambió para quien usa la plataforma, no
reemplaza `git log` ni el detalle de cada change en `openspec/changes/`.

## [0.8.0] - 2026-12-05

### Agregado

- Skill portable para mantener el historial de cambios curado y generar/verificar
  su JSON (`change: add-changelog-skill`).
- Runbook de deploy de producción con Coolify CLI, validaciones y protección de
  secretos (`change: coolify-deploy-agent-runbook`).

## [0.7.0] - 2026-12-04

### Agregado

- Notas de actividad con tipo intención o retroalimentación, separadas en el prompt de
  análisis (`change: add-analysis-inputs`).
- Detalle de ejercicios de fuerza con retroalimentación por ejercicio y campo de
  retroalimentación de la sesión (`change: add-analysis-inputs`).

## [0.6.0] - 2026-12-04

### Agregado

- Historial de cambios versionado en `CHANGELOG.md`, con las versiones anteriores
  reconstruidas desde los changes archivados (`change: add-changelog`).
- Generación del JSON que consume la PWA y comandos para regenerarlo y verificarlo
  (`change: add-changelog`).
- Vista `/novedades` con el historial completo y entrada **Novedades** en el menú de
  usuario, con indicador de versión no leída (`change: add-changelog`).

### Cambiado

- `docs/changelog.md` pasa a `docs/coros-changelog-watch.md` para distinguirlo del
  historial del producto (`change: add-changelog`).

## [0.5.0] - 2026-12-04

### Agregado

- Identidad visual zancada en favicon, iconos de la PWA y menú de usuario
  (`change: add-zancada-brand`).
- Imagen de Docker y configuración de Nginx para publicar la PWA en producción
  (`change: web-production-deployment`).

### Cambiado

- La sincronización manual acepta días de lookback y el onboarding elige los días de
  la primera carga, con 20 días por defecto (`change: add-initial-sync-days`).

## [0.4.0] - 2026-12-02

### Agregado

- Autenticación por OTP con NoPass.me, sesión de 30 días y protección de los
  endpoints (`change: add-otp-auth`).
- Perfil único con onboarding, historial de peso, zonas de FC y datos importados
  desde COROS (`change: add-profile-onboarding`).
- Sincronización manual completa de actividades, salud y planes desde el dashboard
  (`change: add-manual-sync`).
- Acción **Sincronizar** en el listado de actividades, con resultado por ámbito
  (`change: add-activity-sync-button`).

### Cambiado

- El dashboard usa 7 días por defecto y quita los subtítulos redundantes de las
  listas (`change: adjust-dashboard-defaults`).
- El análisis de actividades incluye métricas FIT por deporte y laps completos
  (`change: enhance-activity-prompt`).
- El prompt de análisis separa lectura histórica y recomendación actual, con
  contexto de la semana y del plan (`change: improve-activity-analysis-context`).

## [0.3.0] - 2026-12-01

### Agregado

- Edición y borrado lógico de actividades migradas, con `manual_override` para que
  la sincronización no pise los cambios (`change: add-activities-crud`).
- Notas de texto por actividad y análisis generado con IA mediante OpenRouter
  (`change: add-activity-notes-ai`).
- Objetivo semanal de running con acumulado, progreso y resultado de la semana
  anterior (`change: add-weekly-running-goal`).

### Cambiado

- Dashboard refinado con próximo workout, sueño y VFC/HRV, rutas `/activities` y
  `/competitions` con paginación de servidor (`change: refine-web-dashboard`).

## [0.2.0] - 2026-11-30

### Agregado

- PWA en SvelteKit con SPA, Tailwind, shell instalable y estados de carga, error y
  vacío (`change: scaffold-web-pwa`).
- Endpoint `GET /dashboard/summary` con agregados de actividades, salud, plan y
  competencias (`change: add-dashboard-api`).
- Registro de competencias, importación desde CSV y vínculo con actividades
  (`change: add-competitions`).
- Vigilancia del changelog del MCP de COROS con snapshots, eventos y estado por
  fuente (`change: monitor-coros-changelog`).

## [0.1.0] - 2026-11-29

### Agregado

- Sonda de validación del MCP de COROS con OAuth, PKCE, herramientas y renovación de
  token (`change: validate-coros-mcp-access`).
- Integración de producción con COROS: registro del cliente, callback, cifrado de
  tokens y estado de la conexión (`change: implement-coros-oauth`).
- Sincronización manual de actividades, descarga de FIT y respuesta cruda de COROS
  (`change: implement-activity-sync`).
- Sincronización de salud diaria, sueño, HRV, frecuencia cardíaca, estrés y
  recuperación (`change: implement-health-sync`).
- Sincronización de solo lectura de la biblioteca de planes y el calendario de
  sesiones (`change: implement-plan-sync`).
