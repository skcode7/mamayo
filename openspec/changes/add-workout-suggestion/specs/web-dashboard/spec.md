# Spec Delta

## ADDED Requirements

### Requirement: Tarjeta de sugerencia de workout

Inicio SHALL mostrar una tarjeta **Sugerencia de workout** cuando no haya una sesión
planificada para el día siguiente o cuando exista una sugerencia pendiente. La tarjeta
SHALL mostrar deporte, duración, fases y justificación, y SHALL ofrecer **Generar**,
**Regenerar**, **Aprobar** y **Descartar** según el estado. Al aprobar, la tarjeta SHALL
mostrar el estado aprobado, la sesión SHALL aparecer como próximo workout y NO SHALL
escribirse en COROS.

#### Scenario: Sin sugerencia

- **WHEN** no hay sesión planificada para mañana ni sugerencia guardada
- **THEN** la tarjeta ofrece **Generar sugerencia**
- **AND** explica que usará el perfil y el historial

#### Scenario: Generar

- **WHEN** el usuario activa **Generar sugerencia**
- **THEN** la tarjeta muestra carga y luego la propuesta con sus fases
- **AND** conserva el resto de Inicio

#### Scenario: Aprobar

- **WHEN** el usuario aprueba una sugerencia pendiente
- **THEN** la tarjeta muestra el estado aprobado
- **AND** la sesión creada aparece como próximo workout
- **AND** la sesión se distingue como generada por la app
- **AND** no escribe en COROS

#### Scenario: Descartar

- **WHEN** el usuario descarta una sugerencia pendiente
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
