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

### P1 — pulido acordado

- Renombrar la pantalla inicial a **Inicio**.
- Quitar los selectores 7/28/90, el texto “Periodo” y el rango de fechas.
- Usar 10 días para ritmo promedio y sueño promedio.
- Quitar las tarjetas de actividades, distancia, duración, HRV y running.
- Agregar la tarjeta **Última Actividad** con acceso al modal de análisis.
- Quitar las secciones de actividades y competencias recientes; mover Competencias al
  menú de usuario.
- Mover “Actualizado…” encima del footer y quitar la negrita de Novedades.
- Corregir la semana del objetivo semanal para que use la fecha local del perfil.
- En Ajustes de IA: modal centrado, un solo **Agregar modelo** fuera del listado y
  razonamiento `high`.
- Paginar Novedades.
- En el modal de análisis: acciones en una fila al final, sin “Último análisis”, hora
  local en el detalle por minuto y retroalimentación general al perder el foco.
- Dejar para un plan posterior la consulta al catálogo de modelos de OpenRouter para
  recomendar modelos por ámbito y costo.

### Fuera de 1.0

- Alta manual de actividades.
- Cumplimiento planificado vs ejecutado (P2).
- Generación de workouts, audio/diario, nutrición, catálogo de fuerza y coach.

## Capabilities

### New Capabilities

<!-- P1 agregará las que correspondan cuando se detalle. -->

### Modified Capabilities

- `web-dashboard`: Inicio compacto, sin selectores ni secciones recientes.
- `goals` y `dashboard`: semana y periodo con la fecha local del perfil.
- `web-ai-settings`: creación única, razonamiento alto y modal centrado.
- `web-changelog`: paginación de novedades.
- `web-activities`: controles del modal de análisis.
- `web-profile`: Competencias en el menú y Novedades sin negrita.

## Impact

- `apps/web/src/routes/+layout.svelte`, `apps/web/vite.config.ts` y el registro del
  service worker.
- `apps/web/src/routes/+page.svelte`, `+page.svelte` de actividades, ajustes de IA y
  novedades; componentes de dashboard y menú.
- `apps/api/app/goals/` y `apps/api/app/dashboard/` para la fecha local.
- `docs/web.md`, `docs/ai.md`, `docs/session-detail.md` y specs relacionadas.
- Sin migraciones de base de datos ni dependencias nuevas. El catálogo de OpenRouter
  queda para un plan posterior.
