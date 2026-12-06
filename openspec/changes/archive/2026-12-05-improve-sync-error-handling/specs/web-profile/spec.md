# Spec Delta

## MODIFIED Requirements

### Requirement: Menú de usuario

El dashboard SHALL mostrar un ícono de usuario en la esquina superior derecha, junto
al selector 7/28/90. El menú SHALL ofrecer Sincronizar, Abrir COROS y Salir, y acceso
al perfil. La acción Sincronizar SHALL mostrar el resultado por ámbito, las
advertencias y los errores accionables que devuelve la API, sin atribuir a COROS una
falla de otra dependencia.

#### Scenario: Abrir menú

- **WHEN** el usuario activa el ícono
- **THEN** ve nickname o email y las acciones
- **AND** el selector de periodo permanece visible

#### Scenario: Sincronizar

- **WHEN** el usuario activa Sincronizar en el menú
- **THEN** se ejecuta la sincronización manual completa
- **AND** el menú se cierra al terminar

#### Scenario: Resultado por ámbito

- **WHEN** la sincronización termina completa o parcial
- **THEN** la web muestra el estado y los contadores de actividades, salud y planes
- **AND** señala el ámbito que falló y el mensaje seguro de la API

#### Scenario: Sincronización con advertencias

- **WHEN** un ámbito completa su trabajo principal pero omite el FIT por S3
- **THEN** la web muestra una advertencia y no un error
- **AND** indica que las actividades sí se actualizaron

#### Scenario: Error de sincronización

- **WHEN** la sincronización falla antes de ejecutar los ámbitos
- **THEN** la web muestra el mensaje accionable de la API
- **AND** no muestra un texto genérico que atribuya la falla a COROS
- **AND** permite reintentar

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
