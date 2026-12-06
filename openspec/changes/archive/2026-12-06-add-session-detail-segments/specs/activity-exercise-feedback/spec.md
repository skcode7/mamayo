# Spec Delta

## ADDED Requirements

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
