# Proposal

## Why

El análisis actual solo recibe el resumen normalizado de la actividad. El FIT ya
guardado contiene frecuencia cardíaca, velocidad, desnivel, cadencia, zancada,
potencia y los laps de la sesión. Aprovechar esos datos mejora el análisis sin que el
usuario tenga que subir capturas de COROS.

## What Changes

- Parsear el FIT con `fitdecode` y guardar métricas estructuradas por actividad.
- Extraer resumen, laps y una estructura probable de la sesión
  (calentamiento–principal–vuelta a la calma).
- Guardar el resultado en `activity_fit_metrics`, con versión del parser y error.
- Parsear al sincronizar un FIT nuevo y ofrecer un backfill para los existentes.
- Exponer `GET /activities/{id}/fit-metrics`.
- Incluir un bloque compacto de métricas FIT en el prompt de análisis, con límites
  para no inflar el contexto.
- Mantener el análisis de actividad sin razonamiento; usar el mismo
  `activity_analysis`.
- No se envían series temporales completas ni se calculan zonas de FC sin perfil.

## Capabilities

### New Capabilities

- `activity-fit-metrics`: extracción, almacenamiento y exposición de métricas FIT, y
  su inclusión acotada en el prompt de análisis.

### Modified Capabilities

Ninguna.

## Impact

- Nueva dependencia `fitdecode`.
- Nueva tabla y migración.
- Nuevo módulo de parsing FIT y repositorio.
- Cambios en la sincronización de actividades y en el servicio de análisis.
- Backfill para actividades ya existentes.
- Tests del parser, repositorio, prompt y backfill.
- Documentación en `docs/fit-metrics.md`, `docs/ai.md` y README.
- Sin cambios en proveedores de IA ni en la UI de análisis.
