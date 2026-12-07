# Proposal

## Why

La app ya cubre el uso diario, pero una 1.0 necesita evitar dos fricciones que ya
aparecieron en producción: la PWA puede seguir usando JS viejo después de un deploy y el
dashboard muestra CTA flotantes que solo dicen “Próximamente”. Antes de congelar 1.0
conviene estabilizar eso y dejar P1 listo para detallar con las notas del usuario.

Este change sigue una regla de trabajo incremental: **el plan es una guía, no una
camisa de fuerza**. P0 se implementa y verifica primero; P1 se detalla cuando el usuario
comparta sus notas y puede ajustar alcance sin perder el objetivo general: una 1.0
estable para probar varios días.

## What Changes

### P0 — estabilidad inmediata

- Detectar una versión nueva de la PWA y mostrar un aviso no bloqueante con **Actualizar**;
  nunca dejar al usuario usando activos viejos sin aviso.
- Revalidar el service worker y comprobar actualizaciones al abrir y al volver a la app.
- Quitar las acciones flotantes de “notas” y “planificación con IA” mientras solo
  muestren “Próximamente”.
- Actualizar la documentación y las specs de dashboard/PWA.

### P1 — pulido acordado, pendiente de detalle

- Navegación y consistencia visual.
- Estados vacíos, de carga y de error; revisión 360 px y escritorio.
- Precisión de la documentación (incluida la diferencia entre offline planeado e
  implementado).
- El usuario aportará las notas concretas antes de implementar P1; en ese momento se
  agregan requisitos y tareas verificables a este mismo change.

### Fuera de 1.0

- Alta manual de actividades.
- Cumplimiento planificado vs ejecutado (P2).
- Generación de workouts, audio/diario, nutrición, catálogo de fuerza y coach.

## Capabilities

### New Capabilities

<!-- P1 agregará las que correspondan cuando se detalle. -->

### Modified Capabilities

- `web-dashboard`: se eliminan las acciones flotantes futuras y se agrega la
  actualización explícita de la PWA.

## Impact

- `apps/web/src/routes/+layout.svelte`, `apps/web/vite.config.ts` y el registro del
  service worker.
- `apps/web/src/routes/+page.svelte`, `apps/web/src/lib/components/FloatingActions.svelte`.
- `docs/web.md` y `openspec/specs/web-dashboard/spec.md`.
- Sin cambios de base de datos ni de API. Sin dependencias nuevas.
