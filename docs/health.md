# Sincronización de salud

Importa indicadores de COROS a `health_daily` y conserva las series originales en
`health_timeseries` y `coros_raw_payload`.

## Herramientas

| Dato | Herramienta |
|---|---|
| Salud diaria | `queryDailyHealthData` |
| Sueño | `querySleepOverview` |
| HRV | `querySleepHrv` |
| Frecuencia cardíaca promedio y en reposo | `queryDailyHealthData` (`metrics: "heartRate"` si el resumen diario no las incluye) |
| Estrés diario | `queryDailyHealthData` (`metrics: "stress"` si el resumen diario no lo incluye) |
| Recuperación actual | `queryEvoLab` (`section: "recovery"`) |
| Serie de health check | `queryHealthCheckTimeSeries` |
| Serie de estrés | `queryStressTimeSeries` |

## Ventanas

Las herramientas con series temporales aceptan como máximo 7 días por llamada. La
sincronización divide el rango solicitado en ventanas consecutivas y consolida por
fecha. `queryDailyHealthData` consulta el rango con `days`; si la respuesta por defecto
no incluye frecuencia cardíaca o estrés, se solicita la métrica correspondiente con
`startDate`/`endDate` o `days` y se consolida sin sobrescribir valores presentes.
`queryEvoLab` se consulta sin fechas para el estado actual de recuperación.

## Normalización

`health_daily` tiene una fila por fecha con pasos, calorías, ejercicio, estrés, sueño
(score, duración, etapas y porcentajes), HRV, frecuencia cardíaca y recuperación. Los
campos ausentes quedan nulos y una segunda sincronización actualiza solo los valores
presentes, sin borrar los que cargó otra herramienta.
El campo `Test RHR` de `queryDailyHealthData` se normaliza como frecuencia cardíaca en
reposo.

`health_timeseries` guarda las series de HRV, health check y estrés como bloques de
texto por fecha. `coros_raw_payload` conserva la respuesta completa de cada
herramienta.

## Endpoints

```bash
curl -X POST "http://localhost:8000/integrations/coros/sync/health?days=7"
curl "http://localhost:8000/health/daily?limit=20"
curl "http://localhost:8000/health/hrv?limit=20"
```

## Alcance

Estos datos son indicadores de bienestar, no información médica. La plataforma no
diagnostica ni sustituye una valoración profesional. La recuperación actual se asocia
a la fecha de la sincronización.
