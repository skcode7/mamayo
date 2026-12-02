# Spec Delta

## Purpose

Ofrecer onboarding y perfil editable, con historial de peso y métricas, y un menú de
usuario que centraliza las acciones del encabezado.

## ADDED Requirements

### Requirement: Onboarding

La PWA SHALL mostrar `/onboarding` después del login cuando el perfil no esté
completo. SHALL permitir importar COROS, editar los datos, confirmar peso y zonas, y
guardar el perfil.

#### Scenario: Primer acceso

- **WHEN** el usuario inicia sesión sin perfil
- **THEN** la app redirige a `/onboarding`
- **AND** no muestra el dashboard

#### Scenario: Importar COROS

- **WHEN** el usuario activa importar
- **THEN** se prellenan los datos disponibles
- **AND** puede editar antes de guardar

#### Scenario: Guardar

- **WHEN** el usuario completa los datos mínimos
- **THEN** la app envía el onboarding
- **AND** navega al dashboard

#### Scenario: Sin COROS

- **WHEN** la importación falla
- **THEN** la app permite entrada manual
- **AND** muestra el error sin bloquear

#### Scenario: Onboarding ya hecho

- **WHEN** el perfil está completo
- **THEN** `/onboarding` redirige al dashboard

### Requirement: Página de perfil

La PWA SHALL exponer `/profile` con datos editables, peso, condición física, zonas y
preferencias. SHALL mostrar historial de peso, sueño, HRV, FC de reposo y fitness.

#### Scenario: Editar datos

- **WHEN** el usuario guarda cambios válidos
- **THEN** la web envía `PATCH /profile`
- **AND** actualiza la vista sin recargar

#### Scenario: Registrar peso

- **WHEN** el usuario agrega un peso
- **THEN** la web envía la medición
- **AND** actualiza el peso actual y el historial

#### Scenario: Historial

- **WHEN** el usuario revisa historial
- **THEN** ve peso, sueño, HRV, FC de reposo y fitness
- **AND** los días sin dato aparecen vacíos

#### Scenario: Zonas

- **WHEN** el usuario revisa sus zonas de FC
- **THEN** ve las zonas guardadas o la acción para calcularlas
- **AND** no se inventan zonas sin FC máxima

### Requirement: Menú de usuario

El dashboard SHALL mostrar un ícono de usuario en la esquina superior derecha, junto
al selector 7/28/90. El menú SHALL ofrecer Sincronizar, Abrir COROS y Salir, y acceso
al perfil.

#### Scenario: Abrir menú

- **WHEN** el usuario activa el ícono
- **THEN** ve nickname o email y las acciones
- **AND** el selector de periodo permanece visible

#### Scenario: Sincronizar

- **WHEN** el usuario activa Sincronizar en el menú
- **THEN** se ejecuta la sincronización manual completa
- **AND** el menú se cierra al terminar

#### Scenario: Abrir COROS

- **WHEN** el usuario activa Abrir COROS
- **THEN** se abre COROS en una pestaña nueva
- **AND** se usa `rel="noopener noreferrer"`

#### Scenario: Salir

- **WHEN** el usuario activa Salir
- **THEN** se revoca la sesión
- **AND** vuelve a `/login`

#### Scenario: Acceso al perfil

- **WHEN** el usuario activa su nombre o “Perfil”
- **THEN** navega a `/profile`

#### Scenario: Acciones fuera del encabezado

- **WHEN** el dashboard se muestra
- **THEN** Sincronizar, Abrir COROS y Salir no están como botones sueltos
- **AND** viven en el menú de usuario

### Requirement: Diseño y accesibilidad

El menú y las páginas de perfil SHALL ser mobile-first, operables por teclado, con
foco visible y sin desbordes en 360 px.

#### Scenario: Menú móvil

- **WHEN** se abre en 360 px
- **THEN** el menú no se sale de la pantalla
- **AND** las acciones son alcanzables con Tab

#### Scenario: Formularios

- **WHEN** el usuario recorre onboarding o perfil con teclado
- **THEN** los campos y botones reciben foco visible
- **AND** los errores se anuncian
