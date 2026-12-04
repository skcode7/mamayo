# Spec Delta

## ADDED Requirements

### Requirement: Indicación para el análisis

La API SHALL aceptar en `POST /activities/{id}/analysis` un cuerpo opcional con
`indication`, de hasta 1000 caracteres. Si la indicación no está vacía, la API SHALL
guardarla como nota de tipo `indication` de la actividad y SHALL incluirla en el prompt.

#### Scenario: Con indicación

- **WHEN** se genera un análisis con una indicación no vacía
- **THEN** la actividad queda con una nota de tipo `indication`
- **AND** el prompt guardado incluye la indicación en su sección

#### Scenario: Sin indicación

- **WHEN** se genera un análisis sin cuerpo o con indicación vacía
- **THEN** no se crea nota de indicación
- **AND** el prompt no incluye la sección de indicación

#### Scenario: Indicación demasiado larga

- **WHEN** la indicación supera 1000 caracteres
- **THEN** la API responde `422`
- **AND** no llama al proveedor

### Requirement: Prompt con retroalimentación separada

El prompt de análisis SHALL separar la intención declarada, la indicación para ese
análisis y la retroalimentación del usuario. En fuerza, SHALL incluir una sección de
retroalimentación por ejercicio cuando exista. Cuando no existan notas de un tipo, SHALL
indicarlo y no inventar contenido.

#### Scenario: Retroalimentación completa

- **WHEN** la actividad tiene intención, indicación, retroalimentación de sesión y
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
