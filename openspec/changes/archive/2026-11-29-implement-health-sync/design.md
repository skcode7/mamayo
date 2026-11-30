# Design

## Context

La API ya tiene OAuth, tokens cifrados, sincronización de actividades y almacenamiento de payloads crudos. La validación confirmó que COROS devuelve salud, sueño, HRV, frecuencia cardíaca, estrés y recuperación como texto formateado para un LLM, con límites de 7 días en varias herramientas. Ver `proposal.md` y las delta specs.

## Goals / Non-Goals

**Goals:**

- Importar indicadores de salud y recuperación bajo demanda.
- Normalizar los valores diarios clave y conservar las series originales.
- Respetar ventanas de 7 días y evitar duplicados.
- Exponer consultas básicas para el futuro coach.

**Non-Goals:**

- Diagnosticar, interpretar médicamente o generar recomendaciones.
- Sincronizar planes, entrenamientos o actividades.
- Crear UI o gráficos.
- Calcular métricas derivadas como carga de entrenamiento.

## Decisions

### Modelo diario único

`health_daily` tiene una fila por fecha y columnas opcionales para pasos, calorías, minutos de ejercicio, estrés, sueño (score, duración, etapas), HRV (promedio, baseline, rango, evaluación), frecuencia cardíaca (promedio y reposo) y recuperación. Un solo registro evita joins para el dashboard y tolera que cada herramienta llegue en momentos distintos.

### Series crudas separadas

`health_timeseries` guarda payloads de series (HRV, estrés, health check) por fecha y métrica. No se normalizan en esta etapa: el análisis detallado puede hacerse después sin perder información. Se reutiliza `coros_raw_payload` para el payload completo de cada herramienta.

### Ventanas de 7 días

El servicio divide el rango solicitado en ventanas de hasta 7 días para `querySleepHrv`, `queryStressTimeSeries` y `queryHealthCheckTimeSeries`, y usa rangos explícitos cuando la herramienta lo permite. Los resultados se consolidan por fecha y se descartan duplicados.

### Idempotencia por fecha

La clave única de `health_daily` es la fecha. El repositorio actualiza solo los campos presentes en la nueva respuesta, sin borrar indicadores que otra herramienta ya había cargado. Las series se reemplazan por `(date, metric)` para evitar duplicados.

### Endpoints

- `POST /integrations/coros/sync/health?days=7`: sincronización manual.
- `GET /health/daily?from=YYYY-MM-DD&to=YYYY-MM-DD&limit=...&offset=...`.
- `GET /health/hrv?from=...&to=...`.

Todos excluyen payloads crudos, tokens y series temporales.

### Errores parciales

Cada herramienta se ejecuta de forma independiente. Si una falla, se registra en `sync_runs` y se conservan los datos de las demás. Sin conexión, la API responde `409`. No se reintenta en bucle.

## Risks / Trade-offs

- **Formatos de texto distintos por herramienta** → parsers separados con fixtures sintéticos y payload crudo como respaldo.
- **Datos faltantes o días sin medición** → columnas opcionales y no crear filas vacías.
- **Límite de 7 días** → división en ventanas y pruebas de consolidación.
- **Sobrescritura entre herramientas** → actualización por campo, no reemplazo total.
- **Costo de muchas llamadas** → una sincronización manual, concurrencia limitada y timeout.
- **Privacidad** → datos de salud restringidos, sin exposición de payloads y sin diagnóstico.

## Migration Plan

1. Crear `health_daily` y `health_timeseries` con Alembic.
2. Desplegar y ejecutar `alembic upgrade head`.
3. Probar 7 días reales y verificar consolidación e idempotencia.
4. Rollback: eliminar las tablas nuevas; no afecta actividades ni OAuth.

## Open Questions

- Qué indicadores adicionales normalizar cuando el coach los necesite.
- Si la recuperación actual debe guardarse como snapshot diario o solo como último valor.
