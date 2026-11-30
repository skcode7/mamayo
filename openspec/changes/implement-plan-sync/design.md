# Design

## Context

La API ya sincroniza actividades y salud, con tokens cifrados, payloads crudos y `sync_runs` con scope. La validación mostró que las herramientas de planes devuelven texto con planes, sesiones y detalles, y que el detalle está limitado a 28 días por llamada. Ver `proposal.md` y las delta specs.

## Goals / Non-Goals

**Goals:**

- Importar planes, calendario y detalle de planes activos.
- Normalizar planes y sesiones para consultas y futura evaluación de cumplimiento.
- Evitar duplicados y actualizar reprogramaciones.
- Conservar el detalle original.

**Non-Goals:**

- Crear, modificar, reprogramar o borrar planes en COROS.
- Sincronizar la biblioteca completa de workouts.
- Implementar UI, calendario visual o evaluación de cumplimiento.
- Generar recomendaciones de IA.

## Decisions

### Dos tablas normalizadas

`training_plans` guarda el plan externo, nombre, estado, origen, semanas, fechas y conteo de fases/sesiones. `scheduled_workouts` guarda la sesión con fecha, nombre, deporte, estado, duración/distancia/carga estimadas y referencia al plan. El detalle completo queda en `coros_raw_payload`; no se modelan fases y series internas en esta etapa.

### Clave estable de sesión

La fecha no es una clave estable porque una sesión puede reprogramarse. `scheduled_workouts` usa `external_key` único: `plan:{plan_id}:{id_in_plan}` para sesiones de plan y `standalone:{id_in_plan}` para sesiones independientes. Así una reprogramación actualiza la fila en lugar de duplicarla.

### Parseo de texto por herramienta

`queryTrainingPlanLibrary`, `queryTrainingSchedule` y `queryTrainingPlanDetails` devuelven texto. El parser separa planes, sesiones y bloques de detalle, tolera campos opcionales y conserva el payload crudo. Un bloque inválido se omite y se cuenta.

### Ventanas de detalle

El calendario se consulta por el rango solicitado. El detalle de planes se consulta en ventanas de hasta 28 días; los resultados se consolidan por plan y sesión. Los planes completados se importan sin detalle profundo para no gastar llamadas.

### Endpoints

- `POST /integrations/coros/sync/plans?from=YYYY-MM-DD&to=YYYY-MM-DD`: sincronización manual.
- `GET /training-plans?status=&limit=&offset=`.
- `GET /training-schedule?from=&to=&sport_type=`.

Las respuestas excluyen payloads y detalles internos; los `idInPlan` no se muestran al usuario final.

### Errores parciales

Cada herramienta se ejecuta por separado. Si falla el calendario, los planes ya importados se conservan. Sin conexión, `409`. No se reintenta en bucle ni se escribe en COROS.

## Risks / Trade-offs

- **Formato de texto variable** → parser con fixtures y payload crudo para reprocesar.
- **Sesiones reprogramadas** → clave estable por plan/sesión, no por fecha.
- **Planes largos** → ventanas de 28 días y consolidación.
- **IDs internos** → no exponerlos en la API; usarlos solo como claves.
- **Datos incompletos** → columnas opcionales y actualización parcial.
- **Sin escritura** → el alcance queda limitado a lectura; cualquier cambio se hace en la app de COROS.

## Migration Plan

1. Crear `training_plans` y `scheduled_workouts` con Alembic.
2. Desplegar y ejecutar `alembic upgrade head`.
3. Sincronizar un rango y verificar planes, calendario y reprogramaciones.
4. Rollback: eliminar las tablas nuevas; no afecta actividades, salud ni OAuth.

## Open Questions

- Importar la biblioteca de workouts en un cambio posterior.
- Modelar fases y pasos de entrenamiento cuando el coach los necesite.
