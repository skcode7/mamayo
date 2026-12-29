# Spec Delta

## MODIFIED Requirements

### Requirement: Frecuencia cardíaca, estrés y recuperación

La API SHALL importar frecuencia cardíaca promedio y en reposo, estrés diario y recuperación actual desde las herramientas vigentes: `queryDailyHealthData` con sus métricas y `queryEvoLab` con `section: "recovery"`. Los valores diarios SHALL normalizarse y las respuestas SHALL conservarse en el payload crudo.

#### Scenario: Serie diaria

- **WHEN** COROS devuelve frecuencia cardíaca promedio, frecuencia cardíaca en reposo o estrés diario en `queryDailyHealthData`
- **THEN** la API actualiza el registro de cada fecha con los campos presentes
- **AND** conserva la respuesta original

#### Scenario: Recuperación actual

- **WHEN** COROS devuelve el estado de recuperación desde `queryEvoLab`
- **THEN** la API guarda el porcentaje, nivel y tiempo estimado
- **AND** lo asocia a la fecha de la sincronización

#### Scenario: Métrica ausente

- **WHEN** la respuesta no incluye uno de los indicadores
- **THEN** el campo correspondiente no se sobrescribe con un valor inventado
- **AND** la sincronización continúa con los demás indicadores
