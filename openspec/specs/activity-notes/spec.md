# activity-notes Specification

## Purpose
Permitir guardar notas de texto asociadas a una actividad para conservar sensaciones y contexto del entrenamiento.

## Requirements

### Requirement: Notas de actividad

La API SHALL permitir listar, crear, editar y borrar notas de texto de una actividad
activa. Cada nota SHALL tener contenido no vacío, un tipo (`intention` o `feedback`),
fecha de creación y fecha de actualización. Las notas creadas sin tipo SHALL tratarse
como `intention`. Las notas de una actividad eliminada no SHALL exponerse.

#### Scenario: Crear nota

- **WHEN** se envía un contenido válido a `POST /activities/{id}/notes`
- **THEN** la API crea la nota y la devuelve
- **AND** queda asociada a la actividad

#### Scenario: Tipo de nota

- **WHEN** se crea una nota con `kind` `feedback` o sin `kind`
- **THEN** la API guarda el tipo indicado o `intention`
- **AND** responde `422` si el tipo no es `intention` ni `feedback`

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
