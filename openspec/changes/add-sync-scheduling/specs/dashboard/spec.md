# Spec Delta

## ADDED Requirements

### Requirement: Próximo workout no completado

El dashboard SHALL mostrar como próximo workout la primera sesión planificada desde
hoy cuyo estado no sea `Completed`. Si la sesión de hoy ya está completada, SHALL
pasar a la siguiente.

#### Scenario: Sesión de hoy completada

- **WHEN** la sesión planificada de hoy está `Completed`
- **THEN** el dashboard muestra la siguiente sesión no completada
- **AND** no repite la sesión ya hecha

#### Scenario: Sin sesiones pendientes

- **WHEN** no hay sesiones no completadas desde hoy
- **THEN** muestra “Sin sesión planificada”
- **AND** no inventa una sesión

#### Scenario: Sesión futura

- **WHEN** la próxima sesión es el 4-dic y está `Not started`
- **THEN** la tarjeta muestra esa fecha y duración
- **AND** el enlace a COROS sigue disponible
