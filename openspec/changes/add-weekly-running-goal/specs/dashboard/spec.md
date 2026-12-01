# Spec Delta

## ADDED Requirements

### Requirement: Objetivo semanal en el resumen

El resumen de `GET /dashboard/summary` SHALL incluir `weekly_goal` con el objetivo
vigente, la distancia de running de la semana actual y la de la semana anterior. La
semana SHALL ir de lunes a domingo. Si no hay objetivo, `target_distance_meters`
SHALL ser `null` y las distancias SHALL seguir presentes.

#### Scenario: Objetivo definido

- **WHEN** existe un objetivo semanal
- **THEN** el resumen incluye el objetivo y las dos semanas
- **AND** el porcentaje se puede calcular con la distancia actual

#### Scenario: Sin objetivo

- **WHEN** no existe un objetivo
- **THEN** `weekly_goal.target_distance_meters` es `null`
- **AND** las distancias de la semana actual y anterior se incluyen igualmente
