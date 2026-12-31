# Spec Delta

## MODIFIED Requirements

### Requirement: Deporte compatible

La API SHALL preferir la sesión planificada vinculada explícitamente a la actividad, aunque tenga otra fecha local. Si no existe vínculo explícito, SHALL buscar por fecha local y deporte compatible, sin exigir estructura por fases para reconocer la sesión. Si hay más de una opción, NO SHALL elegir una al azar. Las fases solo SHALL usarse cuando la estructura sea utilizable.

#### Scenario: Sesión vinculada explícitamente

- **WHEN** la actividad tiene una sesión planificada vinculada de forma explícita
- **THEN** la API usa esa sesión aunque la fecha local haya cambiado
- **AND** solo muestra fases si la sesión conserva estructura utilizable

#### Scenario: Un workout compatible

- **WHEN** hay exactamente una sesión compatible del mismo día local
- **THEN** la API la usa para el detalle cuando tiene fases utilizables
- **AND** no requiere estructura para conservar la asociación a nivel de sesión

#### Scenario: Códigos COROS equivalentes

- **WHEN** la sesión planificada conserva un código de deporte equivalente al de la actividad, como `100` para running
- **THEN** la API reconoce la compatibilidad antes de buscar el detalle
- **AND** usa el vínculo explícito o la coincidencia única sin modificar la estructura original

#### Scenario: Varios workouts compatibles

- **WHEN** hay dos o más sesiones compatibles del mismo día y no hay vínculo explícito
- **THEN** la API no elige una
- **AND** devuelve los laps medidos disponibles

#### Scenario: Deporte distinto

- **WHEN** una sesión no tiene un deporte compatible con la actividad
- **THEN** la API no la usa como plan de esa actividad
- **AND** devuelve los laps medidos o una lista vacía
