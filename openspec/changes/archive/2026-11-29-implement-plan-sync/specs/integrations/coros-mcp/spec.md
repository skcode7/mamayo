# Spec Delta

## ADDED Requirements

### Requirement: Herramientas de planes en el MCP

La API SHALL invocar `queryTrainingPlanLibrary`, `queryTrainingSchedule` y `queryTrainingPlanDetails` para el scope `plans`, y SHALL conservar el payload crudo de cada herramienta.

#### Scenario: Sincronización de planes

- **WHEN** se solicita el scope `plans`
- **THEN** la API consulta la biblioteca, el calendario y el detalle de los planes activos
- **AND** guarda un payload por herramienta

#### Scenario: Herramienta no disponible

- **WHEN** una herramienta de planes falla
- **THEN** la API registra el error de esa herramienta
- **AND** conserva los planes y sesiones ya importados

### Requirement: Rangos y detalle de planes

La API SHALL consultar el calendario por rango de fechas y SHALL respetar el límite de 28 días por llamada de `queryTrainingPlanDetails`, dividiendo el detalle en ventanas cuando sea necesario.

#### Scenario: Calendario extendido

- **WHEN** se solicita un rango de calendario mayor a una semana
- **THEN** la API consulta el rango solicitado
- **AND** consolida las sesiones por fecha

#### Scenario: Detalle extenso

- **WHEN** un plan supera 28 días de detalle
- **THEN** la API consulta el detalle en ventanas
- **AND** no duplica sesiones
