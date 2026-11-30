# Proposal

## Why

La plataforma ya importa actividades, salud y planes, pero los resultados oficiales de carreras son información propia que COROS no necesariamente contiene. Con ~20 competencias de 13 años, registrar esos resultados permite comparar rendimiento real, calibrar objetivos y dar contexto histórico al coach.

## What Changes

- Crear una sección de competencias con resultados oficiales.
- Registrar fecha, nombre, disciplina, distancia, tiempo oficial, ritmo, puesto, categoría, ubicación y notas.
- Importar el historial existente desde CSV.
- Vincular opcionalmente una competencia con una actividad de COROS.
- Consultar y filtrar competencias por fecha, disciplina y distancia.
- No se escriben resultados en COROS ni se inventan datos faltantes.

## Capabilities

### New Capabilities

- `competitions`: resultados oficiales de carreras, con importación histórica y vínculo a actividades.

### Modified Capabilities

Ninguna.

## Impact

- Nueva tabla `competitions`.
- Nuevos endpoints CRUD, importación CSV y consulta.
- Nuevo módulo `app/competitions/` con modelo, repositorio, parser CSV y router.
- Sin dependencias nuevas.
- No hay cambios en `apps/web`; la pantalla queda para un cambio posterior.
