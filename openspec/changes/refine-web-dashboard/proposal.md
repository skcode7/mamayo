# Proposal

## Why

La primera versión del dashboard muestra más detalle del necesario y no ofrece accesos
directos a COROS ni a las acciones que vienen. Después de revisarlo, se busca una
pantalla más concisa, con métricas clave, atajos al detalle en COROS y puntos de
entrada claros para notas y planificación con IA.

## What Changes

- Quitar las secciones “Por deporte”, “Salud” y “Plan y próximas sesiones”.
- Mantener el primer grupo de tarjetas: actividades, distancia, duración y ritmo.
- Agregar un segundo grupo con próximo workout planificado, sueño promedio, VFC/HRV
  promedio y distancia de running del periodo.
- Resaltar en rojo el sueño promedio menor a 7 horas y la VFC/HRV promedio menor a
  50 ms.
- Agregar un botón en el encabezado que abra el dashboard de COROS.
- Agregar “Ver todas” en actividades recientes hacia una ruta interna `/activities`.
- Crear `/activities` con tabla paginada en servidor, infinite scrolling, “Cargar más”
  y acciones de notas/IA como entry points “Próximamente”.
- Agregar “Ver todas” en competencias recientes hacia una página interna.
- Crear `/competitions` con una tabla paginada en servidor, infinite scrolling y
  acción “Cargar más”. El listado no se carga completo de una vez.
- Agregar dos botones flotantes: grabar notas y entrar a planificación con IA.
  En esta iteración son entry points visuales que muestran “Próximamente”; no graban
  audio ni ejecutan IA.
- Ajustar la documentación y verificar la interfaz en móvil y escritorio.

## Capabilities

### New Capabilities

- `web-competitions`: listado interno de competencias.
- `web-activities`: listado interno de actividades migradas y entry points de notas/IA.

### Modified Capabilities

- `web-dashboard`: secciones, métricas clave, atajos a COROS y acciones flotantes.

## Impact

- Cambios en `apps/web/src/routes/+page.svelte` y componentes del dashboard.
- Nuevas rutas `apps/web/src/routes/competitions/+page.svelte` y
  `apps/web/src/routes/activities/+page.svelte`.
- Nuevas funciones de cliente para `GET /competitions` y `GET /activities`.
- Sin cambios en la API, la base de datos ni dependencias backend.
- Documentación en `docs/web.md` y `apps/web/README.md`.
