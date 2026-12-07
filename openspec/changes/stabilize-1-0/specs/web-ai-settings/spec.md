# Spec Delta

## ADDED Requirements

### Requirement: Creación única y razonamiento alto

La página SHALL ofrecer una sola acción **Agregar modelo** fuera del listado y NO SHALL
repetirla dentro de cada tipo de uso. El selector de razonamiento SHALL incluir `none`,
`low`, `medium` y `high`. El modal SHALL quedar centrado en escritorio y móvil.

#### Scenario: Agregar desde la cabecera

- **WHEN** el usuario activa **Agregar modelo**
- **THEN** se abre el formulario con el selector de tipo de uso
- **AND** no ve botones de agregar dentro de cada grupo

#### Scenario: Razonamiento alto

- **WHEN** el usuario abre el selector de razonamiento
- **THEN** puede elegir ninguno, bajo, medio o alto

#### Scenario: Modal centrado

- **WHEN** el modal se abre en escritorio
- **THEN** queda centrado en la ventana
- **AND** no queda pegado a una esquina
