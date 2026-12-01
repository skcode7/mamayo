# Proposal

## Why

El home muestra el entrenamiento acumulado, pero no permite saber si se está
cumpliendo un objetivo semanal de kilómetros. El usuario quiere definir ese objetivo
y verlo arriba de las tarjetas, junto con el resultado de la semana anterior.

## What Changes

- Nuevo modelo y migración para el objetivo semanal de running, con historial por
  semana efectiva.
- Endpoints `GET` y `PUT /goals/weekly-running`.
- Cálculo de la distancia de running de la semana actual y la anterior, con semana
  lunes–domingo.
- Nuevo campo `weekly_goal` en `GET /dashboard/summary`.
- Widget en el home, sobre todas las tarjetas, con acumulado vs objetivo, progreso y
  resultado de la semana anterior.
- Formulario para definir o cambiar el objetivo en el home.
- Sin perfil completo ni mediciones; el objetivo queda independiente y se podrá
  vincular al perfil más adelante.
- Sin IA ni cambios en la sincronización de COROS.

## Capabilities

### New Capabilities

- `goals`: objetivo semanal de running, historial y progreso lunes–domingo.

### Modified Capabilities

- `dashboard`: el resumen incluye el objetivo semanal y su progreso.
- `web-dashboard`: el home muestra y permite editar el objetivo semanal.

## Impact

- Nueva tabla y migración de Alembic.
- Nuevo módulo `app/goals/` con repositorio, servicio, schemas y router.
- Cambios en `app/dashboard/` para incluir `weekly_goal`.
- Cambios en `apps/web` para el widget y el formulario.
- Tests de API para objetivo, progreso y dashboard.
- Documentación en `docs/goals.md`, `docs/dashboard.md` y `docs/web.md`.
- Sin dependencias nuevas.
