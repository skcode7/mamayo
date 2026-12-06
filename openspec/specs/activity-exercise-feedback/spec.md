# activity-exercise-feedback Specification

## Purpose
Guardar la retroalimentación del usuario por ejercicio de una sesión de fuerza, con una
clave estable derivada de los datos del FIT, para decidir cargas y ejercicios en las
sesiones siguientes.

## Requirements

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

#### Scenario: Clave de ejercicio en la sesión

- **WHEN** una sesión tiene varios sets de trabajo de la misma categoría y subtipo
- **THEN** se agrupan en una sola fila con una sola clave
- **AND** la clave es `categoría:subtipo`, con subtipo vacío si COROS no lo entregó

#### Scenario: Ejercicio fuera de la sesión

- **WHEN** se guarda retroalimentación con una clave que no existe en los sets de trabajo de la sesión
- **THEN** la API responde `404`
- **AND** no guarda nada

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

### Requirement: Ejercicios de la sesión

La API SHALL exponer `GET /activities/{id}/exercises` con una fila por ejercicio de
trabajo de la sesión. Cada fila SHALL incluir clave, nombre, series, repeticiones, tiempos
por serie, rango de peso, volumen, descanso promedio, FC promedio y máxima, y la
retroalimentación guardada si existe. Una actividad sin métricas FIT parseadas SHALL
devolver una lista vacía.

#### Scenario: Sesión de fuerza

- **WHEN** la actividad tiene sets de trabajo parseados
- **THEN** la API devuelve una fila por ejercicio con sus series y peso
- **AND** la FC promedio se pondera por duración de cada serie

#### Scenario: Sin métricas FIT

- **WHEN** la actividad no tiene métricas FIT parseadas
- **THEN** la API devuelve una lista vacía
- **AND** no falla

### Requirement: Retroalimentación por segmento

La API SHALL aceptar retroalimentación para fases planificadas y laps medidos con las
claves `phase:<n>` y `lap:<n>`, además de las claves de ejercicio existentes. La entrada
SHALL guardarse en la misma tabla por actividad y clave, con máximo 2000 caracteres. Una
clave que no exista en el detalle de la sesión SHALL responder `404`.

#### Scenario: Nota en una fase

- **WHEN** se envía texto a la clave `phase:<n>` de una fase del detalle
- **THEN** la API guarda o reemplaza la retroalimentación de esa fase
- **AND** la devuelve en el detalle de la sesión

#### Scenario: Nota en un lap

- **WHEN** se envía texto a la clave `lap:<n>` de un lap medido
- **THEN** la API guarda o reemplaza la retroalimentación de ese lap
- **AND** no la mezcla con la de un ejercicio

#### Scenario: Clave fuera de la sesión

- **WHEN** la clave no corresponde a ningún segmento del detalle
- **THEN** la API responde `404`
- **AND** no guarda nada

#### Scenario: Texto vacío

- **WHEN** se envía texto vacío para una clave existente
- **THEN** la API borra la entrada
- **AND** responde `204`

#### Scenario: Límite de texto

- **WHEN** el texto supera 2000 caracteres
- **THEN** la API responde `422`
- **AND** no guarda la entrada
