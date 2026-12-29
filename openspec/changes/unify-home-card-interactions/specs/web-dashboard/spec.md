# Spec Delta

## ADDED Requirements

### Requirement: Activación directa de tarjetas de Inicio

Las tarjetas **Última actividad**, **Seguimiento de sesiones** y **Sugerencia de
workout** SHALL activar su acción principal al tocar o hacer clic en su superficie,
sin requerir un botón o indicador separado. SHALL conservar enlaces secundarios que
tengan un destino distinto.

#### Scenario: Abrir última actividad

- **WHEN** el usuario activa la superficie principal de Última actividad
- **THEN** se abre el diálogo de análisis de esa actividad
- **AND** **Ver todas** conserva su navegación independiente al historial

#### Scenario: Abrir seguimiento de sesiones

- **WHEN** el usuario activa la tarjeta **Seguimiento de sesiones**
- **THEN** la PWA navega a `/training-schedule`
- **AND** la tarjeta no requiere activar un control separado

#### Scenario: Activación por teclado

- **WHEN** el usuario enfoca con Tab una de estas tarjetas y la activa con Enter si es
  un enlace, o con Enter o Espacio si es un botón
- **THEN** se ejecuta la misma acción que al tocar o hacer clic
- **AND** el foco es visible

## MODIFIED Requirements

### Requirement: Tarjeta de sugerencia de workout

Inicio SHALL mostrar una tarjeta **Sugerencia de workout** cuando no haya una sesión
planificada para el día siguiente o cuando exista una sugerencia pendiente. La tarjeta
SHALL mostrar deporte, duración, fases y justificación; cuando haya una propuesta, SHALL
mantener controles explícitos de **Regenerar**, **Aprobar** y **Descartar** según el
estado. Cuando la generación esté disponible y aún no exista propuesta, la superficie
principal de la tarjeta SHALL activar **Generar**. Al aprobar, la tarjeta SHALL mostrar
el estado aprobado, la sesión SHALL aparecer como próximo workout y NO SHALL escribirse
en COROS.

#### Scenario: Sin sugerencia

- **WHEN** no hay sesión planificada para mañana ni sugerencia guardada
- **THEN** la superficie principal de la tarjeta permite generar una sugerencia con
  toque, clic o teclado
- **AND** explica que usará el perfil y el historial
- **AND** no requiere un botón **Generar sugerencia** separado

#### Scenario: Generar

- **WHEN** el usuario activa la tarjeta para generar una sugerencia
- **THEN** la tarjeta muestra carga y luego la propuesta con sus fases
- **AND** conserva el resto de Inicio

#### Scenario: Aprobar

- **WHEN** el usuario aprueba una sugerencia pendiente mediante su control explícito
- **THEN** la tarjeta muestra el estado aprobado
- **AND** la sesión creada aparece como próximo workout
- **AND** la sesión se distingue como generada por la app
- **AND** no escribe en COROS

#### Scenario: Descartar

- **WHEN** el usuario descarta una sugerencia pendiente mediante su control explícito
- **THEN** la tarjeta vuelve al estado sin sugerencia

#### Scenario: Ya hay sesión planificada

- **WHEN** existe una sesión planificada para mañana
- **THEN** Inicio muestra esa sesión como próximo workout
- **AND** no muestra la tarjeta de sugerencia

#### Scenario: Sin configuración

- **WHEN** falta el modelo de `workout_generation` o su clave
- **THEN** la tarjeta muestra un mensaje accionable con enlace a Ajustes de IA
- **AND** no inventa una propuesta

#### Scenario: Móvil y escritorio

- **WHEN** la tarjeta se revisa en 360 px y en escritorio
- **THEN** las fases y acciones son legibles y operables por teclado
- **AND** no hay desbordes horizontales
