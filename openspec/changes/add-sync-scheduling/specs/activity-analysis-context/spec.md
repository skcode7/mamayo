# Spec Delta

## ADDED Requirements

### Requirement: Próxima sesión actual no completada

El contexto actual del análisis SHALL usar la primera sesión planificada desde hoy
cuyo estado no sea `Completed`. La sesión histórica posterior a la actividad MAY
incluir sesiones completadas, porque forma parte de la lectura del pasado.

#### Scenario: Sesión de hoy completada

- **WHEN** la sesión planificada de hoy está completada
- **THEN** el prompt usa la siguiente sesión pendiente
- **AND** la recomendación no propone repetir la sesión ya hecha

#### Scenario: Sin sesión pendiente

- **WHEN** no hay sesiones pendientes desde hoy
- **THEN** el prompt dice que no hay sesión planificada
- **AND** no inventa un entrenamiento

#### Scenario: Lectura histórica

- **WHEN** se analiza una actividad pasada
- **THEN** la próxima sesión después de la actividad puede ser una sesión ya
  completada
- **AND** se usa solo para la lectura histórica, no para la recomendación actual
