# Spec Delta

## ADDED Requirements

### Requirement: Prompt con retroalimentación separada

El prompt de análisis SHALL separar la intención declarada y la retroalimentación del
usuario. En fuerza, SHALL incluir una sección de retroalimentación por ejercicio cuando
exista. Cuando no existan notas de un tipo, SHALL indicarlo y no inventar contenido.

#### Scenario: Retroalimentación completa

- **WHEN** la actividad tiene intención, retroalimentación de sesión y
  retroalimentación por ejercicio
- **THEN** el prompt muestra cada una en su sección
- **AND** la retroalimentación por ejercicio aparece en una sección justo después de la
  tabla de ejercicios, con el nombre de cada ejercicio

#### Scenario: Sin retroalimentación

- **WHEN** la actividad no tiene notas de retroalimentación
- **THEN** el prompt indica que no hay retroalimentación del usuario
- **AND** no supone un juicio sobre la sesión

#### Scenario: Recomendación con retroalimentación

- **WHEN** existe retroalimentación por ejercicio
- **THEN** la recomendación para la próxima sesión puede considerarla
- **AND** no propone cargas ni ejercicios que no estén en los datos
