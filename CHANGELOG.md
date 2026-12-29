# Historial de cambios

Todos los cambios relevantes de Mamayo se documentan aquí. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.1/) y el versionado
[SemVer](https://semver.org/lang/es/). La versión **1.0.0** fija el estado estable para
uso personal diario; los módulos posteriores se versionan como `1.x`.

El historial es curado: resume lo que cambió para quien usa la plataforma, no
reemplaza `git log` ni el detalle de cada change en `openspec/changes/`.

## [1.1.0] - 2026-12-29

### Agregado

- Seguimiento de sesiones planificadas frente a actividades registradas en
  `/training-schedule`, con comparación de métricas disponibles y detalle por fases
  cuando hay datos compatibles (`change: compare-planned-actual-sessions`).
- Vínculos manuales entre sesiones y actividades compatibles, incluso cuando sus fechas
  difieren, sin asociar automáticamente parejas ambiguas
  (`change: compare-planned-actual-sessions`).

### Cambiado

- Las tarjetas de Inicio activan su acción principal desde la superficie; se mantienen
  independientes **Ver todas**, las decisiones de sugerencias y el acceso a COROS. Los
  enlaces internos usan **Volver a inicio** (`change: unify-home-card-interactions`).

## [1.0.1] - 2026-12-28

### Corregido

- Se actualizaron las consultas de salud, actividad y condición física a las
  herramientas vigentes del MCP de COROS; la FC en reposo también reconoce `Test RHR`
  (`change: migrate-coros-mcp-tools`).

## [1.0.0] - 2026-12-13

### Agregado

- Versión estable para uso personal diario: perfil, COROS, sincronización manual,
  historial, dashboard Inicio, salud, planes, competencias y objetivo semanal.
- Detalle de sesión por fases o laps con notas por segmento y frecuencia cardíaca.
- Análisis con IA por actividad y ajustes de modelos desde la PWA.
- Sugerencia de workout aprobable para el día siguiente, guardada como sesión local.

### Cambiado

- Inicio compacto con métricas de 10 días, última actividad y aviso de actualización de
  la PWA.
- Fechas y semanas calculadas con la zona horaria del perfil.
- Quedan fuera de 1.0: escritura de workouts en COROS (fase 3), alta manual de
  actividades, cumplimiento planificado vs ejecutado, diario de audio, transcripción,
  nutrición, catálogo de fuerza y coach diario.

## [0.12.0] - 2026-12-13

### Agregado

- Sugerencia de workout para el día siguiente cuando no hay sesión planificada, con
  deporte, duración, fases, intensidad y justificación basada en el contexto real
  (`change: add-workout-suggestion`).
- Aprobación de la sugerencia como sesión local marcada como generada por la app, lista
  para la futura escritura en COROS (`change: add-workout-suggestion`).
- Acciones para generar, regenerar, aprobar y descartar la sugerencia desde Inicio
  (`change: add-workout-suggestion`).

## [0.11.0] - 2026-12-07

### Agregado

- Inicio compacto con objetivo semanal, ritmo y sueño de 10 días, próximo workout y
  última actividad con acceso al análisis (`change: stabilize-1-0`).
- Aviso no bloqueante de nueva versión de la PWA con acción para actualizar
  (`change: stabilize-1-0`).
- Ajustes de IA con una sola acción de alta, razonamiento `none`/`low`/`medium`/`high`
  y modal centrado (`change: stabilize-1-0`).
- Novedades paginadas en bloques de cinco versiones (`change: stabilize-1-0`).
- Modal de análisis con acciones al final, detalle por minuto en hora local y
  retroalimentación general al perder el foco (`change: stabilize-1-0`).

### Corregido

- La semana del objetivo y el periodo del resumen usan la fecha local del perfil
  (`change: stabilize-1-0`).
- Los textos “Volver a inicio” y el menú de usuario en la esquina superior derecha en
  móvil (`change: stabilize-1-0`).

## [0.10.0] - 2026-12-06

### Agregado

- Detalle de sesión en `/activities` para fuerza, running, trail y ciclismo, con fases
  planificadas o laps medidos y notas por segmento
  (`change: add-session-detail-segments`).
- Importación del detalle de workouts sueltos de running, trail y ciclismo desde COROS
  (`change: add-session-detail-segments`).
- Resumen de frecuencia cardíaca, zonas y detalle por minuto para gym cardio
  (`change: add-session-detail-segments`).
- Serie de FC por minuto en las métricas FIT y reparseo automático de actividades
  antiguas (`change: add-session-detail-segments`).

### Corregido

- Gravel Bike y otros deportes de bicicleta se reconocen como ciclismo en el detalle,
  el historial y el prompt (`change: add-session-detail-segments`).
- El detalle de bici muestra velocidad en lugar de ritmo
  (`change: add-session-detail-segments`).

## [0.9.0] - 2026-12-05

### Agregado

- Preferencias de entrenamiento en `/profile` para días, duración, equipo, deportes y
  notas (`change: add-workout-foundation`).
- Pantalla **Ajustes de IA** en `/settings/ai`, con acceso desde el menú de usuario,
  para crear, editar, habilitar, marcar default y eliminar modelos por tipo de uso
  (`change: add-workout-foundation`).
- Tipo de uso `workout_generation` con razonamiento bajo o medio y `DELETE
  /ai/models/{id}` (`change: add-workout-foundation`).
- Contexto de generación de workouts con perfil, carga de 7 y 14 días, días
  consecutivos y próximos 7 días con huecos (`change: add-workout-foundation`).
- Estructura disponible de las sesiones planificadas en `scheduled_workouts.structure`
  (`change: add-workout-foundation`).

## [0.8.1] - 2026-12-05

### Corregido

- La sincronización manual ya no se detiene por una configuración S3 inválida: las
  actividades, salud y planes continúan y el FIT se omite con una advertencia
  (`change: improve-sync-error-handling`).
- El dashboard y `/activities` muestran la causa real de un fallo de sincronización
  (COROS, S3/FIT o error inesperado), en lugar de atribuir todo a COROS
  (`change: improve-sync-error-handling`).

### Cambiado

- La API normaliza los endpoints S3 y devuelve códigos de error estables con el
  detalle por ámbito en `/sync/manual` (`change: improve-sync-error-handling`).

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
