# training-plans Specification

## Purpose
Mantener un historial propio de planes, fases y sesiones agendadas de COROS para evaluar planificación, cumplimiento y relación con las actividades realizadas.

## Requirements

### Requirement: Sincronización de la biblioteca de planes

La API SHALL consultar `queryTrainingPlanLibrary` y SHALL persistir cada plan con su identificador externo, nombre, estado, origen, duración en semanas y fechas disponibles. La respuesta cruda SHALL conservarse.

#### Scenario: Plan activo

- **WHEN** COROS devuelve un plan en progreso
- **THEN** la API lo guarda con estado y duración
- **AND** conserva el payload crudo

#### Scenario: Plan completado

- **WHEN** COROS devuelve un plan completado
- **THEN** la API lo guarda sin marcarlo como activo
- **AND** no lo modifica en COROS

### Requirement: Sincronización del calendario

La API SHALL consultar `queryTrainingSchedule` para un rango de fechas y SHALL persistir cada sesión con fecha, identificador de sesión, plan asociado, nombre, deporte, estado y métricas disponibles.

#### Scenario: Sesión de plan

- **WHEN** una sesión pertenece a un plan
- **THEN** la API guarda la referencia al plan
- **AND** conserva la fecha y el identificador de sesión

#### Scenario: Sesión independiente

- **WHEN** una sesión no pertenece a un plan
- **THEN** la API la guarda con plan nulo
- **AND** no falla la sincronización

### Requirement: Detalle de planes activos

La API SHALL importar `queryTrainingPlanDetails` para los planes activos y SHALL conservar fases y sesiones en el payload crudo. La API SHALL exponer un resumen del plan con cantidad de fases y sesiones.

#### Scenario: Plan con detalle

- **WHEN** se sincroniza un plan activo
- **THEN** la API guarda su detalle crudo
- **AND** actualiza el resumen de fases y sesiones

#### Scenario: Detalle no disponible

- **WHEN** COROS no devuelve detalle para un plan
- **THEN** el plan se conserva con su resumen básico
- **AND** la sincronización continúa

### Requirement: Idempotencia de planes y sesiones

La API SHALL usar el identificador externo del plan como clave única y una clave estable por sesión: plan + identificador de sesión, o independiente + identificador de sesión. Una sincronización repetida SHALL actualizar sin duplicar, incluso si la sesión cambia de fecha.

#### Scenario: Sincronización repetida

- **WHEN** se sincroniza dos veces el mismo rango
- **THEN** no se duplican planes ni sesiones
- **AND** los campos cambiados se actualizan

#### Scenario: Sesión reprogramada

- **WHEN** una sesión cambia de fecha en COROS
- **THEN** la API actualiza su fecha usando la clave estable
- **AND** no deja una copia en la fecha anterior

### Requirement: Consulta de planes y calendario

La API SHALL exponer los planes y las sesiones ordenados por fecha, con paginación y filtros por estado, deporte y rango. Las respuestas SHALL excluir payloads crudos y tokens.

#### Scenario: Listado de planes

- **WHEN** se consultan los planes
- **THEN** la API devuelve una página con estado y resumen
- **AND** no incluye el detalle crudo

#### Scenario: Calendario por rango

- **WHEN** se consulta el calendario entre dos fechas
- **THEN** la API devuelve las sesiones del rango
- **AND** incluye el plan asociado cuando existe

### Requirement: Sincronización manual y errores

La API SHALL ejecutar la sincronización de planes solo bajo demanda, SHALL registrar la ejecución con `scope: plans` y SHALL responder `409` si COROS no está conectado. La API no SHALL crear, modificar ni borrar planes o sesiones en COROS.

#### Scenario: Sin conexión

- **WHEN** se solicita sincronizar planes sin conexión
- **THEN** la API responde `409` con un mensaje accionable

#### Scenario: Falla del MCP

- **WHEN** una herramienta de planes falla
- **THEN** la ejecución registra el error
- **AND** los planes ya importados se conservan

### Requirement: Estructura normalizada de sesiones planificadas

La API SHALL conservar en `scheduled_workouts.structure` el `Course JSON` disponible de
`queryTrainingPlanDetails`, incluyendo deporte y las fases o pasos que COROS exponga.
Cuando COROS solo entregue el tipo de deporte, la estructura SHALL reflejar ese límite
sin inventar ejercicios, series, pesos ni duraciones.

#### Scenario: Running con detalle

- **WHEN** COROS devuelve fases o pasos para una sesión de running
- **THEN** la API los guarda en la estructura de la sesión
- **AND** conserva el JSON original disponible

#### Scenario: Fuerza sin detalle

- **WHEN** COROS devuelve solo `sportType` para una sesión de fuerza
- **THEN** la API guarda únicamente ese dato
- **AND** la sesión se presenta sin ejercicios ni pesos

#### Scenario: Estructura ausente

- **WHEN** una sesión no tiene `Course JSON`
- **THEN** la estructura queda nula
- **AND** la API no inventa contenido

#### Scenario: Re-sincronización

- **WHEN** se repite la sincronización de la misma sesión
- **THEN** la estructura se actualiza sin duplicar la sesión
- **AND** los campos no disponibles se conservan nulos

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

### Requirement: Sesiones locales generadas por la app

La API SHALL distinguir las sesiones creadas por la app de las importadas desde COROS con
`origin: "app"` y `origin: "coros"`. Las sesiones locales SHALL usar una clave externa
propia y NO SHALL ser sobrescritas ni duplicadas por la sincronización de COROS. La fase
3 SHALL poder usarlas para crear el workout en COROS.

#### Scenario: Crear sesión local

- **WHEN** se aprueba una sugerencia
- **THEN** la sesión se guarda con `origin: "app"` y una clave propia
- **AND** su estructura conserva las fases propuestas

#### Scenario: Sync de COROS

- **WHEN** se ejecuta la sincronización de planes
- **THEN** las sesiones `origin: "app"` se conservan
- **AND** no se duplican ni se sobreescriben

#### Scenario: Preparación para COROS

- **WHEN** la fase 3 consulte las sesiones locales
- **THEN** puede identificarlas por `origin: "app"`
- **AND** conserva el vínculo con la sugerencia aprobada
