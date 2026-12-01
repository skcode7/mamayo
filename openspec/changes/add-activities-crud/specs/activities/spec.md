# Spec Delta

## ADDED Requirements

### Requirement: Consulta individual de actividad

La API SHALL exponer `GET /activities/{id}` con los datos normalizados de la
actividad. La respuesta no SHALL incluir payloads crudos, claves S3 ni URLs firmadas.
Una actividad inexistente o eliminada SHALL responder `404`.

#### Scenario: Actividad existente

- **WHEN** se consulta una actividad activa por su id
- **THEN** la API devuelve sus datos normalizados
- **AND** omite `raw_payload_id`, `s3_key` y URLs firmadas

#### Scenario: Actividad eliminada

- **WHEN** se consulta una actividad con `deleted_at`
- **THEN** la API responde `404`

### Requirement: Edición protegida de actividades migradas

La API SHALL permitir editar una actividad con `PATCH /activities/{id}`. La edición
SHALL marcar la actividad con `manual_override` y la sincronización de COROS no SHALL
sobrescribir los campos editados. `external_id` y `sport_type` no SHALL modificarse.

#### Scenario: Editar datos

- **WHEN** se envía un cambio válido de nombre, ubicación, fecha, distancia, duración,
  FC o calorías
- **THEN** la API actualiza la actividad y la marca con `manual_override`
- **AND** el ritmo se recalcula si cambian distancia y duración

#### Scenario: Sincronización posterior

- **WHEN** COROS devuelve la misma actividad después de una edición
- **THEN** la sincronización conserva los valores editados
- **AND** no borra `manual_override`

#### Scenario: Campos inmutables

- **WHEN** se intenta cambiar `external_id` o `sport_type`
- **THEN** la API responde `422`

### Requirement: Borrado lógico de actividades

La API SHALL eliminar una actividad con `DELETE /activities/{id}` marcando
`deleted_at`, sin borrar la fila. La actividad eliminada no SHALL aparecer en el
listado ni en la consulta individual. La sincronización posterior SHALL conservar la
marca y no SHALL revivir la actividad.

#### Scenario: Eliminar actividad

- **WHEN** se elimina una actividad activa
- **THEN** la API responde `204`
- **AND** la actividad deja de aparecer en `GET /activities`

#### Scenario: Sincronización posterior a la eliminación

- **WHEN** COROS devuelve una actividad eliminada
- **THEN** la sincronización no limpia `deleted_at`
- **AND** la actividad sigue oculta

#### Scenario: Eliminar dos veces

- **WHEN** se elimina una actividad ya eliminada
- **THEN** la API responde `404`
