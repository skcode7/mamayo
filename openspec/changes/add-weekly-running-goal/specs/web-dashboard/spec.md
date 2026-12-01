# Spec Delta

## ADDED Requirements

### Requirement: Objetivo semanal en el home

El home SHALL mostrar, sobre las tarjetas, el objetivo semanal de running, la
distancia acumulada de la semana actual, el porcentaje de avance y el resultado de la
semana anterior. SHALL permitir definir o cambiar el objetivo en kilómetros.

#### Scenario: Objetivo con progreso

- **WHEN** existe un objetivo y actividades de running en la semana
- **THEN** el home muestra acumulado, objetivo y porcentaje
- **AND** muestra la distancia de la semana anterior

#### Scenario: Objetivo sin actividades

- **WHEN** existe un objetivo pero no hay actividades esta semana
- **THEN** el acumulado es `0`
- **AND** el porcentaje es `0%`

#### Scenario: Sin objetivo

- **WHEN** no hay objetivo definido
- **THEN** el home muestra una acción para definirlo
- **AND** sigue mostrando el resultado de la semana anterior si existe

#### Scenario: Editar objetivo

- **WHEN** el usuario guarda un objetivo en kilómetros
- **THEN** la web lo envía en metros a la API
- **AND** actualiza el widget sin recargar la página

#### Scenario: Valor inválido

- **WHEN** el usuario intenta guardar cero o un valor negativo
- **THEN** la interfaz muestra un error de validación
- **AND** no envía la petición
