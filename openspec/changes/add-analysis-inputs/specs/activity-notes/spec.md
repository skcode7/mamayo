# Spec Delta

## MODIFIED Requirements

### Requirement: Notas de actividad

La API SHALL permitir listar, crear, editar y borrar notas de texto de una actividad
activa. Cada nota SHALL tener contenido no vacío, un tipo (`intention`, `indication` o
`feedback`), fecha de creación y fecha de actualización. Las notas creadas sin tipo SHALL
tratarse como `intention`. Las notas de una actividad eliminada no SHALL exponerse.

#### Scenario: Crear nota

- **WHEN** se envía un contenido válido a `POST /activities/{id}/notes`
- **THEN** la API crea la nota y la devuelve
- **AND** queda asociada a la actividad

#### Scenario: Tipo de nota

- **WHEN** se crea una nota con `kind` `feedback` o sin `kind`
- **THEN** la API guarda el tipo indicado o `intention`
- **AND** responde `422` si el tipo es `indication`, porque solo se crea desde el análisis

#### Scenario: Notas existentes

- **WHEN** se consultan notas creadas antes de este cambio
- **THEN** la API las devuelve con tipo `intention`
- **AND** no altera su contenido

#### Scenario: Listar notas

- **WHEN** se consultan las notas de una actividad
- **THEN** la API las devuelve ordenadas por creación ascendente
- **AND** incluye el tipo de cada nota
- **AND** no incluye notas de actividades eliminadas

#### Scenario: Editar y borrar

- **WHEN** se edita o borra una nota existente
- **THEN** la API actualiza o elimina la nota
- **AND** responde `404` si la nota no pertenece a la actividad

#### Scenario: Actividad inexistente

- **WHEN** se intenta crear una nota para una actividad inexistente o eliminada
- **THEN** la API responde `404`

## ADDED Requirements

### Requirement: Retroalimentación por ejercicio

La API SHALL permitir guardar, consultar y borrar retroalimentación por ejercicio de una
actividad activa. Cada entrada SHALL identificarse por `exercise_key`, con formato
`categoría:subtipo`, y SHALL tener como máximo una entrada por actividad y clave.

#### Scenario: Guardar retroalimentación

- **WHEN** se envía texto válido a `PUT /activities/{id}/exercise-feedback/{exercise_key}`
- **THEN** la API crea o reemplaza la entrada de esa clave
- **AND** responde con la entrada guardada

#### Scenario: Texto vacío

- **WHEN** se envía texto vacío para una clave existente
- **THEN** la API borra la entrada
- **AND** responde `204`

#### Scenario: Clave repetida en la sesión

- **WHEN** una misma categoría y subtipo aparecen en dos grupos de trabajo de la sesión
- **THEN** la clave del segundo grupo lleva el sufijo `#2`
- **AND** cada grupo conserva su propia retroalimentación

#### Scenario: Actividad inexistente

- **WHEN** la actividad no existe o está eliminada
- **THEN** la API responde `404`

#### Scenario: Consultar retroalimentación

- **WHEN** se consulta `GET /activities/{id}/exercise-feedback`
- **THEN** la API devuelve todas las entradas de la actividad
- **AND** responde una lista vacía si no hay entradas

#### Scenario: Borrar con la actividad

- **WHEN** se borra una actividad
- **THEN** sus entradas de retroalimentación por ejercicio dejan de exponerse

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
análisis y la retroalimentación del usuario. En fuerza, SHALL incluir una columna de
retroalimentación por ejercicio cuando exista. Cuando no existan notas de un tipo, SHALL
indicarlo y no inventar contenido.

#### Scenario: Retroalimentación completa

- **WHEN** la actividad tiene intención, indicación, retroalimentación de sesión y
  retroalimentación por ejercicio
- **THEN** el prompt muestra cada una en su sección
- **AND** la tabla de ejercicios muestra el texto junto a su fila

#### Scenario: Sin retroalimentación

- **WHEN** la actividad no tiene notas de retroalimentación
- **THEN** el prompt indica que no hay retroalimentación del usuario
- **AND** no supone un juicio sobre la sesión

#### Scenario: Recomendación con retroalimentación

- **WHEN** existe retroalimentación por ejercicio
- **THEN** la recomendación para la próxima sesión puede considerarla
- **AND** no propone cargas ni ejercicios que no estén en los datos
