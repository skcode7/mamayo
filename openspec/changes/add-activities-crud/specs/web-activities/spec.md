# Spec Delta

## ADDED Requirements

### Requirement: Gestión de actividades en el listado

La ruta `/activities` SHALL ofrecer acciones de editar y eliminar por actividad. La
edición SHALL abrir un formulario con los campos permitidos y la eliminación SHALL
pedir confirmación. Después de guardar o eliminar, el listado SHALL actualizarse sin
recargar la página.

#### Scenario: Editar actividad

- **WHEN** el usuario guarda cambios válidos
- **THEN** la web envía `PATCH /activities/{id}`
- **AND** el listado refleja los nuevos valores

#### Scenario: Cancelar edición

- **WHEN** el usuario cierra el formulario sin guardar
- **THEN** no se envía ninguna petición
- **AND** la actividad conserva sus valores

#### Scenario: Eliminar actividad

- **WHEN** el usuario confirma la eliminación
- **THEN** la web envía `DELETE /activities/{id}`
- **AND** la actividad desaparece del listado

#### Scenario: Cancelar eliminación

- **WHEN** el usuario cancela la confirmación
- **THEN** no se envía ninguna petición

#### Scenario: Acceso móvil

- **WHEN** el listado se usa en móvil
- **THEN** las acciones de editar y eliminar son alcanzables por teclado
- **AND** tienen nombres accesibles
