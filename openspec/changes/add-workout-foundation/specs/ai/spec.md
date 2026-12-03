# Spec Delta

## ADDED Requirements

### Requirement: Eliminación de configuración de IA

La API SHALL permitir eliminar una configuración de IA por su id. Si la configuración
no existe, SHALL responder `404`. Si era default, el tipo de uso SHALL quedar sin
default hasta que se configure otro. La operación NO SHALL exponer claves ni secretos.

#### Scenario: Eliminar modelo

- **WHEN** se elimina una configuración existente
- **THEN** la API responde sin contenido
- **AND** la configuración deja de aparecer en el listado

#### Scenario: Modelo inexistente

- **WHEN** se intenta eliminar un id que no existe
- **THEN** la API responde `404`

#### Scenario: Default eliminado

- **WHEN** se elimina el default de un `use_type`
- **THEN** ese tipo de uso queda sin default
- **AND** los procesos que lo requieran fallan con un error controlado

### Requirement: Proceso de generación de workouts

La API SHALL reconocer `workout_generation` como `use_type`. Su default SHALL poder
usar `reasoning.effort` `low` o `medium` y SHALL ser independiente del modelo de
`activity_analysis`.

#### Scenario: Modelo propio

- **WHEN** existe un default habilitado de `workout_generation`
- **THEN** el proceso puede resolverlo sin usar el default de `activity_analysis`
- **AND** conserva su propio `prompt_append`

#### Scenario: Sin default

- **WHEN** no existe default de `workout_generation`
- **THEN** el proceso responde que falta configuración
- **AND** no reutiliza silenciosamente otro tipo de uso

#### Scenario: Razonamiento configurado

- **WHEN** el default define `reasoning.effort` `low` o `medium`
- **THEN** el adaptador reenvía esa configuración al proveedor
