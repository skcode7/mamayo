# Spec Delta

## Purpose

Permite revisar en Mamayo qué se planificó y qué actividad quedó registrada para cada sesión, y resolver manualmente asociaciones que no se pueden inferir con seguridad.

## ADDED Requirements

### Requirement: Comparación visible por sesión

La PWA SHALL ofrecer `/training-schedule` para consultar sesiones planificadas de todos los deportes y, cuando exista, su actividad asociada. SHALL mostrar solo métricas disponibles y SHALL reservar el detalle por fases para sesiones con estructura utilizable.

#### Scenario: Sesión con actividad asociada

- **WHEN** el usuario consulta una sesión vinculada
- **THEN** la vista presenta juntas la planificación y la actividad real
- **AND** compara únicamente las métricas presentes en ambos lados

#### Scenario: Sesión sin actividad asociada

- **WHEN** una sesión planificada no tiene actividad vinculada
- **THEN** la vista indica que está pendiente de asociación
- **AND** no la marca automáticamente como incumplida

#### Scenario: Sesión sin fases disponibles

- **WHEN** la sesión no tiene estructura con fases utilizable
- **THEN** la vista conserva la comparación a nivel de sesión
- **AND** no inventa fases ni métricas por fase

#### Scenario: Código COROS equivalente visible

- **WHEN** la sesión planificada usa un código COROS conocido equivalente a un deporte de la aplicación, como `100` para running
- **THEN** la vista muestra el nombre canónico del deporte, como “Running”
- **AND** permite elegir y vincular actividades compatibles de ese deporte

### Requirement: Gestión manual del vínculo

La vista SHALL permitir seleccionar una actividad activa para una sesión planificada y quitar el vínculo existente. SHALL explicar conflictos cuando la actividad o la sesión ya estén asociadas a otra pareja.

#### Scenario: Vincular actividad de otra fecha

- **WHEN** el usuario elige una actividad compatible aunque su fecha local difiera de la planificada
- **THEN** la vista guarda el vínculo manual y actualiza la comparación

#### Scenario: Quitar vínculo

- **WHEN** el usuario confirma que quiere desvincular la actividad
- **THEN** la vista quita solo la asociación
- **AND** conserva la sesión planificada y la actividad

#### Scenario: Conflicto de asociación

- **WHEN** la actividad o la sesión ya están vinculadas a otro elemento
- **THEN** la vista informa el conflicto
- **AND** conserva el vínculo actual hasta que el usuario lo cambie explícitamente

### Requirement: Acceso y estados de la vista

La PWA SHALL enlazar esta vista desde Inicio y SHALL mantenerla operable en móvil y escritorio, con carga, error, vacío, foco visible y controles de teclado.

#### Scenario: Uso en móvil

- **WHEN** el usuario abre la vista a 360 px
- **THEN** las sesiones se presentan en tarjetas legibles sin scroll horizontal
- **AND** las acciones de vincular y desvincular se pueden usar con teclado

#### Scenario: Error de carga

- **WHEN** falla la consulta de sesiones o actividades
- **THEN** la vista muestra un error comprensible y una acción para reintentar

#### Scenario: Sin sesiones

- **WHEN** la consulta no devuelve sesiones planificadas
- **THEN** la vista explica que no hay sesiones para el rango consultado
- **AND** no muestra un error
