# Design

## Context

La API ya tiene actividades y salud. Las competencias son datos oficiales ingresados por el usuario, no provienen de COROS. Ver `proposal.md` y la delta spec.

## Goals / Non-Goals

**Goals:**

- Cargar el historial histórico sin trabajo manual repetitivo.
- Consultar resultados y vincularlos a actividades.
- Evitar duplicados en importaciones sucesivas.

**Non-Goals:**

- Descubrir carreras automáticamente o scrapear sitios oficiales.
- Escribir resultados en COROS.
- Implementar pantalla o gráficos.
- Validar la exactitud del tiempo oficial.

## Decisions

### Tabla `competitions`

Campos: `id`, `date`, `name`, `discipline`, `distance_meters`, `official_time_seconds`, `pace_seconds_per_km`, `overall_position`, `category_position`, `category`, `location`, `event_url`, `notes`, `activity_id`, `source`, `created_at`, `updated_at`. `activity_id` es FK nullable con `ON DELETE SET NULL`.

### Deduplicación lógica

Se usa `(date, normalized_name, distance_meters)` como clave única. El nombre se normaliza a minúsculas, sin acentos ni espacios repetidos. Si existe, la importación actualiza los campos; no crea otra fila. El CSV no necesita un ID externo.

### Importación CSV

Encabezados aceptados: `date,name,discipline,distance_km,time,pace,overall_position,category_position,category,location,event_url,notes`. El parser acepta fechas `YYYY-MM-DD`, tiempos `H:MM:SS` o `MM:SS`, distancias en km y pausas vacías. Cada fila se valida por separado; los errores se devuelven con número de línea.

### Vínculo con actividad

El vínculo es opcional y se valida contra la fecha y la disciplina de la actividad. No se infiere automáticamente para evitar asociaciones incorrectas; el usuario lo confirma. Si la actividad se borra, la competencia se conserva sin vínculo.

### Endpoints

- `POST /competitions`, `GET /competitions`, `GET /competitions/{id}`, `PATCH /competitions/{id}`, `DELETE /competitions/{id}`.
- `POST /competitions/import` con CSV.
- `POST /competitions/{id}/link` con `activity_id` y `DELETE /competitions/{id}/link`.

### Ubicación en el roadmap

Después de `implement-plan-sync` y antes del dashboard/coach. No depende de COROS; puede adelantarse si se quiere cargar el historial antes.

## Risks / Trade-offs

- **Datos históricos incompletos** → campos opcionales y notas; no inventar tiempos ni puestos.
- **Nombres de carrera inconsistentes** → normalización y reporte de posibles duplicados.
- **CSV con formatos variados** → validación por fila y mensajes con línea.
- **Vínculo incorrecto** → validación explícita y opción de desvincular.
- **Privacidad** → los resultados son personales; no se exponen fuera de la API autenticada futura.

## Migration Plan

1. Crear `competitions` con Alembic.
2. Importar el CSV histórico y revisar el resumen de errores.
3. Rollback: eliminar la tabla; no afecta actividades ni salud.

## Open Questions

- Formato exacto del CSV histórico que tiene el usuario.
- Si se quieren adjuntar diplomas o certificados en cambios posteriores.
