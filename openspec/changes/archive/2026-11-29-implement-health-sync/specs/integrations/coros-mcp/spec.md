# Spec Delta

## ADDED Requirements

### Requirement: Herramientas de salud en el MCP

La API SHALL invocar las herramientas de salud de COROS (`queryDailyHealthData`, `querySleepOverview`, `querySleepHrv`, `queryAvgHeartRate`, `queryRestingHeartRate`, `queryStressLevel`, `queryRecoveryStatus`) y SHALL conservar el payload crudo de cada una.

#### Scenario: Sincronización completa

- **WHEN** se solicita el scope `health`
- **THEN** la API ejecuta las herramientas disponibles para el rango
- **AND** guarda un payload crudo por herramienta y ejecución

#### Scenario: Herramienta no disponible

- **WHEN** una herramienta no existe o falla
- **THEN** la API registra el error de esa herramienta
- **AND** continúa con las demás

### Requirement: Ventanas y cuota de salud

La API SHALL respetar el límite de 7 días de las herramientas que lo imponen y SHALL dividir rangos mayores en ventanas consecutivas. La API SHALL evitar llamadas duplicadas para la misma fecha y herramienta dentro de una sincronización.

#### Scenario: Rango mayor a 7 días

- **WHEN** se sincronizan 30 días
- **THEN** la API ejecuta ventanas de hasta 7 días
- **AND** consolida los resultados sin repetir fechas

#### Scenario: Reintento seguro

- **WHEN** una sincronización de salud se reintenta
- **THEN** no se duplican registros ni payloads de la misma fecha y herramienta
