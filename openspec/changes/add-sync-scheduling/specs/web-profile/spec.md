# Spec Delta

## Purpose

Ofrecer un perfil mínimo desde el que se accede a Configuración para gestionar la
sincronización automática, ejecutarla a mano y revisar su estado.

## ADDED Requirements

### Requirement: Perfil y acceso a Configuración

La PWA SHALL exponer `/profile` con un encabezado de perfil y una sección
**Configuración**. El dashboard SHALL ofrecer un enlace visible al perfil.

#### Scenario: Abrir perfil

- **WHEN** el usuario activa el enlace de perfil en el dashboard
- **THEN** navega a `/profile`
- **AND** ve la sección Configuración

#### Scenario: Perfil sin datos personales

- **WHEN** el perfil está en esta versión
- **THEN** no inventa datos personales ni medidas
- **AND** solo muestra identidad mínima y Configuración

#### Scenario: Volver

- **WHEN** el usuario activa volver
- **THEN** regresa al dashboard

### Requirement: Editor de reglas de sincronización

La sección Configuración SHALL listar las reglas con días, hora y estado, y SHALL
permitir crear, editar, activar/desactivar y eliminar reglas.

#### Scenario: Listar reglas

- **WHEN** el usuario abre Configuración
- **THEN** ve las reglas ordenadas por día y hora
- **AND** ve cuáles están activas

#### Scenario: Crear regla

- **WHEN** el usuario guarda una regla válida
- **THEN** la web la envía a la API
- **AND** la lista se actualiza sin recargar

#### Scenario: Editar regla

- **WHEN** el usuario cambia la hora o los días
- **THEN** la web actualiza la regla
- **AND** la siguiente ejecución usa el nuevo horario

#### Scenario: Regla inválida

- **WHEN** la hora o los días no son válidos
- **THEN** la interfaz muestra el error
- **AND** no envía la petición

#### Scenario: Eliminar regla

- **WHEN** el usuario confirma la eliminación
- **THEN** la regla desaparece
- **AND** su historial se conserva

### Requirement: Sincronización manual y estado

Configuración SHALL ofrecer una acción **Sincronizar ahora** que ejecute o encole la
sincronización completa. SHALL mostrar la última ejecución, su estado y las próximas
ventanas.

#### Scenario: Sincronizar ahora

- **WHEN** el usuario activa Sincronizar ahora
- **THEN** la web muestra el estado de carga
- **AND** al terminar muestra el resultado o el error

#### Scenario: Última ejecución

- **WHEN** el usuario abre Configuración
- **THEN** ve la última sincronización y su resultado por ámbito

#### Scenario: Próximas ventanas

- **WHEN** hay reglas activas
- **THEN** Configuración muestra las próximas horas de ejecución
- **AND** las actualiza al cambiar una regla

#### Scenario: Sin reglas

- **WHEN** no hay reglas activas
- **THEN** muestra un estado vacío con la acción para crear una
- **AND** no muestra una próxima ejecución inventada

### Requirement: Estados y accesibilidad

La pantalla SHALL mostrar carga, error, vacío y sin conexión con foco visible y
controles operables por teclado. En 360 px no SHALL desbordarse horizontalmente.

#### Scenario: Error de API

- **WHEN** la API falla
- **THEN** muestra un mensaje comprensible y permite reintentar

#### Scenario: Sin conexión

- **WHEN** el navegador está sin red
- **THEN** explica que no puede sincronizar ni editar reglas
- **AND** conserva lo ya cargado

#### Scenario: Uso móvil

- **WHEN** se usa en 360 px
- **THEN** las reglas se muestran como tarjetas legibles
- **AND** las acciones son alcanzables por teclado
