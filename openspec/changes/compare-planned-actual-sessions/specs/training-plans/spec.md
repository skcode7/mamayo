# Spec Delta

## ADDED Requirements

### Requirement: Asociación única entre sesión planificada y actividad

La API SHALL permitir como máximo una actividad activa por sesión planificada y una sesión planificada por actividad. Un vínculo manual SHALL prevalecer sobre la asociación automática y SHALL conservarse aunque COROS reprograme o re-sincronice la sesión.

#### Scenario: Asociación automática única

- **WHEN** una sesión y una actividad tienen la misma fecha local, deporte compatible y son la única pareja posible
- **THEN** la API las asocia automáticamente
- **AND** la estructura por fases no es requisito para asociarlas

#### Scenario: Códigos COROS equivalentes

- **WHEN** la sesión planificada y la actividad usan códigos COROS que corresponden al mismo deporte canónico, como `100` para running
- **THEN** la API las trata como compatibles para coincidencias automáticas y vínculos manuales
- **AND** conserva intactos los códigos crudos de la estructura de origen

#### Scenario: Coincidencia ambigua

- **WHEN** hay más de una sesión o actividad compatible para una fecha
- **THEN** la API no elige una pareja automáticamente
- **AND** deja los registros disponibles para vinculación manual

#### Scenario: Vínculo manual en otra fecha

- **WHEN** el usuario vincula una actividad compatible de una fecha local distinta
- **THEN** la API guarda la asociación explícita
- **AND** la asociación explícita prevalece sobre futuras coincidencias automáticas

#### Scenario: Re-sincronización o reprogramación

- **WHEN** COROS actualiza o mueve la sesión planificada vinculada manualmente
- **THEN** la API conserva el vínculo con la misma sesión por su identidad estable
- **AND** no crea una asociación duplicada

#### Scenario: Conflicto 1:1

- **WHEN** se intenta vincular una actividad o sesión que ya tiene otra asociación
- **THEN** la API rechaza la operación con un conflicto accionable
- **AND** conserva las asociaciones vigentes

### Requirement: Comparación planificado y realizado por sesión

`GET /training-schedule` SHALL exponer, para todos los deportes, los datos planificados y los de la actividad asociada cuando existan. SHALL comparar solo métricas disponibles y SHALL mostrar el detalle por fases únicamente cuando haya estructura y medidas compatibles.

#### Scenario: Comparación de cualquier deporte

- **WHEN** una sesión de cualquier deporte tiene una actividad asociada
- **THEN** la respuesta incluye los datos disponibles de ambos lados
- **AND** solo calcula diferencias para métricas presentes en ambos

#### Scenario: Datos incompletos

- **WHEN** una métrica falta en el plan o en la actividad
- **THEN** la respuesta conserva los valores disponibles
- **AND** no estima el valor ausente ni un puntaje global de cumplimiento

#### Scenario: Sesión sin estructura por fases

- **WHEN** la sesión no tiene estructura utilizable con fases
- **THEN** la respuesta conserva la comparación a nivel de sesión
- **AND** no inventa valores por fase

#### Scenario: Sesión todavía sin actividad

- **WHEN** una sesión planificada no tiene actividad asociada
- **THEN** la respuesta la identifica como pendiente de asociación
- **AND** no la clasifica como incumplida
