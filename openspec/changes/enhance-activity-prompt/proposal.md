# Proposal

## Why

El análisis actual solo recibe el resumen normalizado de la actividad. El FIT ya
guardado contiene frecuencia cardíaca, ritmo, desnivel, cadencia, zancada, potencia,
laps y, en fuerza, series con peso y repeticiones. Además, COROS entrega esfuerzo
percibido, carga y TE con `getActivityDetail`. Aprovechar esos datos mejora el análisis
sin que el usuario tenga que subir capturas.

## What Changes

- Parsear el FIT de running, fuerza, ciclismo y gym cardio y guardar métricas
  agregadas por actividad.
- Guardar resumen, laps completos, sets de fuerza y splits agregados. No guardar ni
  enviar la serie de registros por segundo.
- Incluir en el resumen: distancia, tiempo en movimiento, tiempo total, pausas, ritmo
  o velocidad media, FC media/máx, cadencia, zancada, potencia, desnivel y
  temperatura promedio.
- Consultar `getActivityDetail` durante el sync para guardar esfuerzo percibido,
  carga de entrenamiento, TE aeróbico/anaeróbico, foco y performance.
- Exponer `GET /activities/{id}/fit-metrics`.
- Construir el prompt con un bloque por deporte: running, fuerza, ciclismo y gym
  cardio. Cualquier otro deporte usa un bloque genérico con el resumen disponible.
- Incluir todos los laps, sin asumir que el lap del medio es el principal.
- Mantener el análisis sin razonamiento y usar el mismo `activity_analysis`.
- No enviar series por segundo, GPS, claves S3, IDs externos ni calcular zonas de FC
  sin perfil.

## Capabilities

### New Capabilities

- `activity-fit-metrics`: extracción, almacenamiento y exposición de métricas FIT
  agregadas, y su inclusión en el prompt de análisis.

### Modified Capabilities

- `activities`: agrega el detalle de COROS por actividad (esfuerzo percibido, carga,
  TE, foco y performance) y su backfill.

## Impact

- Nueva dependencia `fitdecode`.
- Nueva tabla `activity_fit_metrics` y migración.
- Nueva columna `coros_detail` en `activities` y migración.
- Nuevo módulo de parsing FIT, parser de `getActivityDetail` y repositorio.
- Cambios en la sincronización de actividades, en el servicio de análisis y en el
  endpoint de métricas.
- Backfill de FIT y de detalle de COROS para actividades existentes.
- Tests del parser, detalle, repositorio, prompt por deporte y backfill.
- Documentación en `docs/fit-metrics.md`, `docs/ai.md`, README y `apps/api/README.md`.
- Sin cambios en proveedores de IA, en el modelo `activity_analysis` ni en la UI de
  análisis.
