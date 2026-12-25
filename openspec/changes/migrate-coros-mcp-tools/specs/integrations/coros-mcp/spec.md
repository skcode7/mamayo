# Spec Delta

## MODIFIED Requirements

### Requirement: Herramientas de salud en el MCP

La API SHALL invocar las herramientas de salud vigentes de COROS (`queryDailyHealthData`, `querySleepOverview`, `querySleepHrv`, `queryHealthCheckTimeSeries`, `queryStressTimeSeries` y `queryEvoLab` para recuperación) y SHALL conservar el payload crudo de cada una.

#### Scenario: Sincronización completa

- **WHEN** se solicita el scope `health`
- **THEN** la API ejecuta las herramientas disponibles para el rango
- **AND** guarda un payload crudo por herramienta y ejecución

#### Scenario: Herramienta no disponible

- **WHEN** una herramienta no existe o falla
- **THEN** la API registra el error de esa herramienta
- **AND** continúa con las demás
