# Spec Delta

## ADDED Requirements

### Requirement: Estructura normalizada de sesiones planificadas

La API SHALL conservar en `scheduled_workouts.structure` el `Course JSON` disponible de
`queryTrainingPlanDetails`, incluyendo deporte y las fases o pasos que COROS exponga.
Cuando COROS solo entregue el tipo de deporte, la estructura SHALL reflejar ese límite
sin inventar ejercicios, series, pesos ni duraciones.

#### Scenario: Running con detalle

- **WHEN** COROS devuelve fases o pasos para una sesión de running
- **THEN** la API los guarda en la estructura de la sesión
- **AND** conserva el JSON original disponible

#### Scenario: Fuerza sin detalle

- **WHEN** COROS devuelve solo `sportType` para una sesión de fuerza
- **THEN** la API guarda únicamente ese dato
- **AND** la sesión se presenta sin ejercicios ni pesos

#### Scenario: Estructura ausente

- **WHEN** una sesión no tiene `Course JSON`
- **THEN** la estructura queda nula
- **AND** la API no inventa contenido

#### Scenario: Re-sincronización

- **WHEN** se repite la sincronización de la misma sesión
- **THEN** la estructura se actualiza sin duplicar la sesión
- **AND** los campos no disponibles se conservan nulos
