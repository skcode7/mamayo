# health Specification

## Purpose
Mantener un historial propio de salud y recuperación —salud diaria, sueño, HRV, frecuencia cardíaca, estrés y recuperación— para relacionarlo con el entrenamiento sin depender de COROS.

## Requirements

### Requirement: Sincronización de salud diaria

La API SHALL consultar `queryDailyHealthData` para el rango solicitado y SHALL persistir un registro por fecha con pasos, calorías, minutos de ejercicio, estrés promedio y resumen de sueño cuando estén presentes.

#### Scenario: Día con datos completos

- **WHEN** COROS devuelve salud diaria para una fecha
- **THEN** la API guarda el registro normalizado de esa fecha
- **AND** conserva el payload crudo asociado

#### Scenario: Día sin datos

- **WHEN** COROS no devuelve datos para una fecha
- **THEN** la API no crea un registro vacío
- **AND** la sincronización continúa

### Requirement: Sueño y HRV

La API SHALL importar `querySleepOverview` y `querySleepHrv` y SHALL guardar score, duración, etapas, HRV promedio, baseline, rango normal y evaluación. La serie temporal de HRV SHALL conservarse como payload crudo.

#### Scenario: Noche con sueño y HRV

- **WHEN** COROS devuelve sueño y HRV para una fecha
- **THEN** la API actualiza el registro diario con ambos indicadores
- **AND** guarda la serie temporal de HRV sin normalizarla

#### Scenario: Solo sueño disponible

- **WHEN** hay sueño pero no HRV para una fecha
- **THEN** el registro diario conserva los datos de sueño
- **AND** los campos de HRV quedan nulos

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

### Requirement: Ventanas de siete días

Las herramientas de salud con límite de 7 días SHALL ejecutarse en ventanas consecutivas cuando el rango solicitado sea mayor. La API SHALL combinar los resultados sin duplicar fechas.

#### Scenario: Rango de 30 días

- **WHEN** se sincronizan 30 días de salud
- **THEN** la API ejecuta las herramientas en ventanas de hasta 7 días
- **AND** devuelve un solo resumen consolidado

#### Scenario: Rango inválido

- **WHEN** se solicita un rango menor a 1 o mayor a 90 días
- **THEN** la API rechaza la solicitud sin llamar a COROS

### Requirement: Idempotencia de salud

La API SHALL usar la fecha como clave única de los registros diarios y SHALL actualizar los indicadores existentes en lugar de duplicarlos. Las series temporales SHALL reemplazarse por fecha y métrica.

#### Scenario: Sincronización repetida

- **WHEN** se sincroniza dos veces el mismo rango
- **THEN** no se crean registros diarios duplicados
- **AND** los valores cambiados se actualizan

### Requirement: Consulta de salud

La API SHALL exponer la salud diaria y el HRV por rango de fechas, ordenados por fecha descendente, con paginación. Las respuestas SHALL excluir payloads crudos, tokens y datos innecesarios.

#### Scenario: Consulta diaria

- **WHEN** se consulta un rango de salud diaria
- **THEN** la API devuelve una página de registros normalizados
- **AND** no incluye el payload crudo

#### Scenario: Consulta de HRV

- **WHEN** se consulta un rango de HRV
- **THEN** la API devuelve los valores diarios y la evaluación
- **AND** no incluye la serie temporal cruda

### Requirement: Errores y alcance no médico

La API SHALL registrar las ejecuciones con `scope: health`, SHALL responder `409` si COROS no está conectado y SHALL no presentar los datos como diagnóstico médico.

#### Scenario: Sin conexión

- **WHEN** se solicita sincronizar salud sin conexión de COROS
- **THEN** la API responde `409` con un mensaje accionable

#### Scenario: Falla parcial

- **WHEN** una herramienta de salud falla
- **THEN** la ejecución registra el error
- **AND** los indicadores de las demás herramientas se conservan
