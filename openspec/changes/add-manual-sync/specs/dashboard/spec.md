# Spec Delta

## ADDED Requirements

### Requirement: Sincronización manual desde el dashboard

El dashboard SHALL ofrecer una acción **Sincronizar** que ejecute la sincronización
manual completa. SHALL mostrar carga, resultado por ámbito y error sin perder los
datos ya cargados.

#### Scenario: Sincronización correcta

- **WHEN** el usuario activa Sincronizar
- **THEN** la acción queda deshabilitada mientras corre
- **AND** al terminar muestra el resultado y recarga el resumen

#### Scenario: Fallo parcial

- **WHEN** un ámbito falla
- **THEN** muestra el error del ámbito
- **AND** mantiene visible el resto del dashboard

#### Scenario: Sin conexión

- **WHEN** el navegador está sin red
- **THEN** no inicia la petición
- **AND** muestra un mensaje comprensible

#### Scenario: Sin duplicados

- **WHEN** el usuario pulsa varias veces
- **THEN** solo hay una sincronización en curso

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
