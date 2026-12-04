# Spec Delta

## ADDED Requirements

### Requirement: Entrada de Novedades en el menú de usuario

El menú de usuario del dashboard SHALL incluir una entrada **Novedades** que navegue a
`/novedades`. La entrada SHALL mostrarse en negrita, SHALL conservar los atajos
existentes a COROS y al perfil, y SHALL ser operable por teclado como el resto de las
acciones del menú.

#### Scenario: Entrada visible

- **WHEN** el usuario abre el menú de usuario
- **THEN** ve la entrada “Novedades” en negrita
- **AND** conserva las entradas de perfil, sincronizar, abrir COROS y salir

#### Scenario: Navegación

- **WHEN** el usuario activa “Novedades”
- **THEN** el menú se cierra
- **AND** la aplicación navega a `/novedades`

#### Scenario: Acceso por teclado

- **WHEN** el usuario recorre el menú con Tab y activa la entrada con Enter
- **THEN** la entrada recibe foco visible
- **AND** navega a `/novedades`

#### Scenario: Indicador de cambio

- **WHEN** existe una versión del historial no vista en el dispositivo
- **THEN** la entrada muestra un indicador visible junto al texto
- **AND** el indicador no sustituye al texto “Novedades”
