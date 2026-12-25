# Spec Delta

## MODIFIED Requirements

### Requirement: Detalle de COROS por actividad

La API SHALL consultar las herramientas vigentes de detalle de actividad de COROS (`queryActivitySummary` y/o `queryActivityDetail`) durante el sync para actividades sin detalle y guardar en `activities.coros_detail` el esfuerzo percibido, carga, TE aeróbico/anaeróbico, foco y performance cuando estén presentes. La consulta SHALL estar acotada por sync y un fallo no SHALL abortar la sincronización.

#### Scenario: Detalle disponible

- **WHEN** COROS devuelve el detalle de una actividad
- **THEN** se guardan esfuerzo percibido, carga, TE aeróbico, TE anaeróbico, foco y performance
- **AND** los campos ausentes quedan nulos

#### Scenario: Actividad sin detalle

- **WHEN** la actividad todavía no tiene `coros_detail`
- **THEN** el prompt omite esfuerzo percibido y carga
- **AND** no inventa valores

#### Scenario: Falla de COROS

- **WHEN** la consulta de detalle falla para una actividad
- **THEN** se registra un aviso
- **AND** la actividad y el resto de la sincronización continúan

#### Scenario: Backfill de detalle

- **WHEN** se ejecuta el backfill de detalle
- **THEN** procesa actividades sin `coros_detail`
- **AND** informa cuántas se actualizaron y cuántas fallaron

#### Scenario: Detalle no expuesto

- **WHEN** se consulta una actividad o sus métricas
- **THEN** la respuesta no incluye el texto crudo del detalle de COROS
- **AND** solo usa los campos normalizados en el análisis
