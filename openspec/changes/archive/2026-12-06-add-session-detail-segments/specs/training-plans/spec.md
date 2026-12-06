# Spec Delta

## ADDED Requirements

### Requirement: Detalle de workouts sueltos

La sincronización de planes SHALL consultar `queryScheduledWorkoutDetails` para los
workouts sueltos del rango y conservar su `Course JSON` y su deporte en la sesión
planificada. Los workouts de un plan SHALL seguir usando `queryTrainingPlanDetails`. Una
respuesta sin JSON SHALL dejar la estructura nula, sin inventar secciones.

#### Scenario: Workout suelto de running

- **WHEN** el calendario tiene un workout suelto de running con secciones
- **THEN** la sesión guarda su deporte y el `Course JSON`
- **AND** conserva el payload crudo de la consulta

#### Scenario: Deporte fuera del alcance

- **WHEN** el workout suelto es de fuerza u otro deporte sin detalle utilizable
- **THEN** la sesión se conserva sin estructura inventada
- **AND** la sincronización no falla

#### Scenario: Sin Course JSON

- **WHEN** la respuesta del workout suelto no trae `Course JSON`
- **THEN** la estructura queda nula
- **AND** no se borran otros datos de la sesión

#### Scenario: Re-sincronización

- **WHEN** se repite la sincronización del mismo workout
- **THEN** la estructura se actualiza sin duplicar la sesión
- **AND** una respuesta sin estructura no borra la que ya estaba guardada

#### Scenario: Error del MCP

- **WHEN** `queryScheduledWorkoutDetails` falla para un workout
- **THEN** la sincronización registra un aviso
- **AND** continúa con los demás workouts y sesiones
