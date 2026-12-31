# Design

## Context

Ver `proposal.md` para la motivación y los deltas de `specs/` para el contrato. Hoy `GET /training-schedule` solo expone sesiones planificadas. La coincidencia usada por el detalle de actividad calcula la fecha local, pero está limitada a running, trail y ciclismo y exige fases estructuradas; además, excluye sesiones `origin: "app"`. `ScheduledWorkout.external_key` permanece estable cuando COROS reprograma una sesión.

## Goals / Non-Goals

**Goals:**

- Usar una única regla de asociación tanto para la comparación del calendario como para el detalle de actividad.
- Preservar el control del usuario sobre los vínculos manuales y evitar emparejamientos ambiguos.
- Reutilizar las métricas normalizadas y el detalle FIT existente sin filtrar payloads crudos, claves S3 ni datos internos.

**Non-Goals:**

- Calcular una nota o porcentaje global de cumplimiento.
- Inferir métricas, fases o ejercicios ausentes.
- Agrupar varias actividades en una sesión planificada.
- Crear, editar o sincronizar planes en COROS.
- Implementar el catálogo o el historial longitudinal de ejercicios.

## Decisions

### Persistir vínculos explícitos; derivar coincidencias automáticas

Agregar a `scheduled_workouts` una referencia nullable a `activities` con restricción única y un estado que distinga selección manual de exclusión manual. La selección manual persiste al re-sincronizar porque apunta a la sesión interna, cuya identidad se conserva por `external_key`. Desvincular una sesión deja registrada la exclusión para que la regla automática no la vuelva a emparejar inmediatamente.

Las coincidencias automáticas se calculan al consultar o reconciliar el calendario, sin convertirlas en vínculos permanentes: solo se muestran cuando existe una pareja única compatible. Así, una actividad nueva que vuelva ambigua la fecha no queda atada a una asociación automática obsoleta. Una selección manual puede ocupar la actividad y excluirla de otras coincidencias automáticas.

La alternativa de persistir todos los emparejamientos automáticos se descarta porque exige limpiar asociaciones si luego cambia la unicidad y complica distinguir una decisión del usuario de una inferencia temporal.

### Emparejar por fecha local y deporte, sin exigir fases

Usar la zona horaria del perfil y la tabla explícita de compatibilidad entre códigos de deporte del plan y de actividad. Normalizar ambos lados con la misma tabla antes de comparar: por ejemplo, el código `100` recibido en una sesión planificada corresponde a running (`1`), igual que la actividad COROS `100`. Aplicar esta regla a la coincidencia automática, el vínculo manual, el detalle de actividad y la etiqueta visible en la PWA. Extender la compatibilidad a todos los deportes disponibles para los que existan códigos conocidos; los códigos sin correspondencia automática quedan seleccionables manualmente. La búsqueda automática exige una única opción en ambos sentidos, incluye sesiones `origin: "app"` y no depende de `structure`.

El vínculo manual valida compatibilidad deportiva normalizada, pero no exige igualdad de fechas. Una asociación explícita tiene prioridad en el detalle de actividad. Sin vínculo explícito, varias coincidencias no se resuelven al azar. La normalización es de dominio y presentación: no modifica los códigos crudos conservados en la estructura ni requiere backfill de las sesiones existentes.

### Exponer la comparación desde el calendario existente

Extender `GET /training-schedule` con un resumen limitado de la actividad asociada, origen del vínculo y pares de valores planificados/realizados. Comparar únicamente magnitudes disponibles en los dos lados y usar unidades canónicas ya existentes. No incluir payloads crudos ni URLs de archivos. Mantener el contrato paginado y sus filtros.

Para fases, reutilizar la lógica existente de `activity-session-detail` y adjuntarla solo cuando el plan tenga estructura utilizable y haya medidas que correspondan. El resumen por sesión funciona también para deportes sin fases.

La PWA tendrá `/training-schedule` como vista interna, con selección de actividad activa mediante el historial existente y acciones explícitas para vincular, reemplazar o quitar un vínculo. En Inicio se agrega un acceso interno y se conserva el atajo externo a COROS.

## Risks / Trade-offs

- **Códigos de deporte incompletos o nuevos** → las pruebas cubren el mapa conocido y los códigos desconocidos quedan sin coincidencia automática, pero pueden vincularse manualmente si son compatibles.
- **Cambio de zona horaria altera la fecha local** → las coincidencias automáticas se recalculan con la zona actual; los vínculos manuales no dependen de la fecha.
- **Unicidad de la relación 1:1** → validar conflictos en servicio y reforzarlos con la restricción única de base de datos; responder un error accionable sin reemplazar vínculos silenciosamente.
- **Datos heterogéneos entre deportes** → exponer valores disponibles por cada lado y limitar diferencias a pares comparables, sin normalizar mediante estimaciones.

## Migration Plan

1. Añadir la referencia nullable, su clave foránea con `ON DELETE SET NULL`, la restricción única y el estado del vínculo manual.
2. No ejecutar backfill ni modificar datos de COROS durante la migración. Las coincidencias automáticas aparecen al consultar el calendario; los vínculos manuales se guardan desde la PWA.
3. Desplegar API y PWA con la migración aditiva habitual (`alembic upgrade head`).
4. Si se revierte la aplicación, conservar las columnas aditivas; no eliminar vínculos persistidos como parte de una reversión.
