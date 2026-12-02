# Design

## Context

El FIT de una actividad de COROS contiene mucho más que el resumen de
`querySportRecords`. En una muestra real de 13,5 km hay 5.298 registros y 3 laps:

- Lap 1: 10 min, 1,38 km, FC media 132.
- Lap 2: 77 min, 12 km, FC media 152.
- Lap 3: 53 s, 0,12 km, FC media 156.

El `session` trae FC, velocidad, desnivel, cadencia, zancada, potencia, temperatura y
calorías. Los laps permiten reconstruir la estructura. Ver `proposal.md` y la delta
spec.

## Goals / Non-Goals

**Goals:**

- Extraer y guardar un resumen FIT por actividad.
- Guardar laps y estructura detectable.
- Incluir un bloque compacto en el prompt de análisis.
- Mantener el análisis sin razonamiento.

**Non-Goals:**

- Enviar la serie temporal completa al modelo.
- Calcular zonas de FC o carga sin perfil.
- Interpretar imágenes o capturas.
- Cambiar el proveedor o el modelo de `activity_analysis`.

## Decisions

### Dependencia `fitdecode`

Se agrega `fitdecode` al backend. El parser lee `session`, `lap` y `record`; usa
`record` solo para métricas derivadas si hacen falta, no se guarda la serie completa.

### Tabla `activity_fit_metrics`

Un registro por actividad:

- `activity_id` único, FK en cascada.
- `status`: `parsed` o `failed`.
- `parser_version`.
- `summary` JSON.
- `laps` JSON.
- `structure` JSON.
- `error`, `parsed_at`, timestamps.

El resumen incluye FC media/máx, ritmo/velocidad media/máx, desnivel, cadencia,
zancada, potencia, temperatura, calorías, distancia, duración y cantidad de registros.
Los laps incluyen distancia, duración, ritmo, FC media/máx, desnivel, cadencia,
zancada y potencia. Los campos ausentes quedan en `null`.

### Estructura de sesión

Si hay al menos 3 laps, el lap más largo concentra más del 50% de la distancia o
duración, y el primero y el último representan menos del 25% cada uno, se etiquetan
como `calentamiento`, `principal` y `vuelta a la calma`. Si los laps son splits
regulares (por ejemplo 1 km), no hay lap dominante y no se inventan fases. Para más de
3 laps, el primero y el último se etiquetan y los intermedios quedan como principal.

### Parseo en sync y backfill

Al descargar un FIT, el servicio de actividades intenta parsearlo y guardar el
registro; un fallo se registra como warning y no aborta la sincronización. Un script
`scripts/parse_fit_metrics.py` recorre actividades con FIT y sin métricas para el
backfill. El reparseo actualiza el registro por `activity_id`.

### Endpoint

`GET /activities/{id}/fit-metrics` devuelve `summary`, `laps` (máximo 20) y
`structure`. Si no hay registro o el parseo falló, responde `404` con el error
correspondiente. No expone series temporales ni claves S3.

### Prompt

Cuando hay métricas, se agrega:

```text
Métricas del FIT:
- FC: media 149, máx 170 ppm
- Ritmo: 6:32 /km; velocidad máxima ...
- Desnivel: +103 / -106 m
- Cadencia: 83 spm; zancada 920 mm
- Potencia: 203 W; temperatura 23 °C
- Estructura: calentamiento 1,38 km, principal 12 km, vuelta a la calma 0,12 km
- Laps: ...
```

Se incluyen hasta 12 laps: si hay más, los primeros 6 y los últimos 6 con la cantidad
omitida. Sin métricas, el prompt conserva el formato básico actual.

### Verificación

Tests del parser con un FIT fixture, repositorio, prompt con/sin métricas y backfill.
El fixture debe ser pequeño y no contener datos personales. Se verifica que un FIT
inválido no rompa el sync y que el prompt no supere el límite de laps.

## Risks / Trade-offs

- **Heurística de estructura** → solo se etiqueta con lap dominante; si no, se deja
  como splits.
- **FIT con campos faltantes** → todos los opcionales son nullable.
- **Crecimiento del prompt** → resumen y máximo 12 laps, sin serie temporal.
- **Backfill costoso** → script manual y por lotes; no se ejecuta en cada request.
- **Privacidad** → el resumen y los laps se envían al proveedor; no se envían datos
  crudos ni coordenadas.

## Migration Plan

1. Agregar `fitdecode`.
2. Crear `activity_fit_metrics`.
3. Desplegar parser, sync y endpoint.
4. Ejecutar backfill de las actividades existentes.
5. Rollback: eliminar la tabla; el análisis vuelve al prompt básico.

## Open Questions

Ninguna.
