# Proposal

## Why

La API ya centraliza actividades, salud, planes y competencias, pero cada consulta
requiere varias peticiones y cálculos repetidos en el cliente. Un resumen read-only
define el contrato del dashboard y evita que la futura PWA reconstruya la misma
agregación.

## What Changes

- Nuevo endpoint `GET /dashboard/summary?days=28` con un resumen del periodo.
- Agregados de actividades: cantidad, distancia, duración, promedio de ritmo y FC,
  y desglose por tipo de deporte.
- Últimos indicadores de salud y promedios del periodo: HRV, FC en reposo,
  recuperación, sueño y estrés.
- Plan activo y próximas sesiones agendadas.
- Competencias recientes y actividades recientes.
- Sin métricas de carga personalizadas (CTL/ATL/TRIMP) hasta que exista perfil y
  zonas de FC.
- Sin escrituras, tablas nuevas ni dependencias nuevas.

## Capabilities

### New Capabilities

- `dashboard`: resumen agregado de solo lectura para la pantalla principal.

### Modified Capabilities

Ninguna.

## Impact

- Nuevo módulo `app/dashboard/` con repositorio, schemas y router.
- Registro del router en `app/main.py`.
- Tests de repositorio, servicio y endpoint.
- Documentación en `docs/dashboard.md`, README y `apps/api/README.md`.
- No hay migraciones ni cambios en actividades, salud, planes o competencias.
