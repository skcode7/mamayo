# Proposal

## Why

El 17 de diciembre de 2026 COROS actualizó su MCP y retiró herramientas que Mamayo
sigue invocando: `getActivityDetail`, `queryAvgHeartRate`, `queryRestingHeartRate`,
`queryStressLevel`, `queryRecoveryStatus` y `queryFitnessAssessmentOverview`. Desde
entonces la sincronización manual muestra advertencias de `error de MCP`, no completa
el detalle de nuevas actividades y deja de importar varios indicadores de salud; la
sincronización del perfil también falla.

## What Changes

- Migrar el detalle de actividades de `getActivityDetail` a las herramientas vigentes
  `queryActivitySummary` y/o `queryActivityDetail`, conservando esfuerzo percibido,
  carga, TE, foco y performance cuando COROS los devuelva.
- Migrar la salud a `queryDailyHealthData` para frecuencia cardíaca promedio, FC en
  reposo y estrés, y a `queryEvoLab` (`section: "recovery"`) para la recuperación
  actual.
- Migrar la importación de condición física del perfil de
  `queryFitnessAssessmentOverview` a `queryEvoLab` (`section: "overview"`).
- Ajustar los parsers y pruebas con respuestas reales de las herramientas nuevas,
  conservando siempre el payload crudo.
- Mantener la degradación parcial: un fallo de una herramienta no aborta los demás
  ámbitos ni borra datos ya importados.

## Capabilities

### New Capabilities

<!-- Ninguna capability nueva. -->

### Modified Capabilities

- `integrations/coros-mcp`: las herramientas de salud y detalle invocadas deben ser
  las vigentes del MCP de COROS.
- `health`: frecuencia cardíaca, estrés y recuperación se importan desde
  `queryDailyHealthData` y `queryEvoLab`.
- `activities`: el detalle de COROS se obtiene con las herramientas vigentes de
  resumen/detalle de actividad.
- `profile`: la condición física se importa con `queryEvoLab`.

## Impact

- `apps/api/app/health/coros.py`, `parser.py` y pruebas de salud.
- `apps/api/app/sports/coros.py`, `detail.py`, `scripts/fetch_activity_details.py` y
  pruebas de actividades.
- `apps/api/app/profile/coros.py` y pruebas de perfil.
- Documentación: `docs/health.md`, `docs/fit-metrics.md`, `docs/profile.md`,
  `docs/ai.md`, `docs/coros-mcp-validation.md` y `apps/api/README.md`.
- Sin migraciones de base, sin cambios en la PWA y sin dependencias nuevas.
