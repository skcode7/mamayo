# Spec Delta

## ADDED Requirements

### Requirement: Sesiones locales generadas por la app

La API SHALL distinguir las sesiones creadas por la app de las importadas desde COROS con
`origin: "app"` y `origin: "coros"`. Las sesiones locales SHALL usar una clave externa
propia y NO SHALL ser sobrescritas ni duplicadas por la sincronización de COROS. La fase
3 SHALL poder usarlas para crear el workout en COROS.

#### Scenario: Crear sesión local

- **WHEN** se aprueba una sugerencia
- **THEN** la sesión se guarda con `origin: "app"` y una clave propia
- **AND** su estructura conserva las fases propuestas

#### Scenario: Sync de COROS

- **WHEN** se ejecuta la sincronización de planes
- **THEN** las sesiones `origin: "app"` se conservan
- **AND** no se duplican ni se sobreescriben

#### Scenario: Preparación para COROS

- **WHEN** la fase 3 consulte las sesiones locales
- **THEN** puede identificarlas por `origin: "app"`
- **AND** conserva el vínculo con la sugerencia aprobada
