# Spec Delta

## Purpose

Guardar la retroalimentación del usuario por ejercicio de una sesión de fuerza, con una
clave estable derivada de los datos del FIT, para decidir cargas y ejercicios en las
sesiones siguientes.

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
