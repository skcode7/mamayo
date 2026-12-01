# Spec Delta

## ADDED Requirements

### Requirement: Notas funcionales en el listado

La acción de notas de `/activities` SHALL abrir un diálogo con las notas de la
actividad, permitir agregar una nota nueva, editar y borrar las existentes, y
actualizar el diálogo sin recargar la página.

#### Scenario: Agregar nota

- **WHEN** el usuario escribe una nota y guarda
- **THEN** la web envía `POST /activities/{id}/notes`
- **AND** la nota aparece en el diálogo

#### Scenario: Editar nota

- **WHEN** el usuario edita una nota y guarda
- **THEN** la web envía `PATCH /activities/{id}/notes/{note_id}`
- **AND** el texto actualizado aparece en el diálogo

#### Scenario: Borrar nota

- **WHEN** el usuario confirma el borrado de una nota
- **THEN** la web envía `DELETE /activities/{id}/notes/{note_id}`
- **AND** la nota desaparece

#### Scenario: Error de notas

- **WHEN** una operación de notas falla
- **THEN** el diálogo muestra un mensaje comprensible
- **AND** conserva las notas ya cargadas

### Requirement: Análisis IA funcional en el listado

La acción de IA de `/activities` SHALL abrir un diálogo que muestre el último
análisis, permita generar uno nuevo y muestre el estado de carga y los errores. No
SHALL iniciar el análisis automáticamente al abrir.

#### Scenario: Generar análisis

- **WHEN** el usuario activa “Generar análisis”
- **THEN** la web envía `POST /activities/{id}/analysis`
- **AND** muestra el resultado y el modelo utilizado

#### Scenario: Análisis existente

- **WHEN** el diálogo se abre y existe un análisis
- **THEN** muestra el último resultado guardado

#### Scenario: Error del análisis

- **WHEN** la generación falla
- **THEN** muestra el error sin cerrar el diálogo
- **AND** permite reintentar

#### Scenario: Acceso móvil

- **WHEN** el listado se usa en móvil
- **THEN** las acciones de notas y análisis son alcanzables por teclado
- **AND** sus diálogos no se desbordan horizontalmente
