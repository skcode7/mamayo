# integrations/coros-changelog Specification

## Purpose
Detectar cambios en el changelog del MCP de COROS, conservar evidencia y generar eventos para revisar nuevas capacidades sin depender de una revisión manual.

## Requirements

### Requirement: Fuentes configurables

El watcher SHALL vigilar al menos el changelog oficial del repositorio de COROS y SHALL permitir una fuente secundaria opcional. Cada fuente SHALL tener nombre, URL, estado habilitado y última revisión.

#### Scenario: Fuente primaria

- **WHEN** el watcher se ejecuta
- **THEN** consulta el changelog oficial por HTTPS
- **AND** registra la fecha de revisión

#### Scenario: Fuente deshabilitada

- **WHEN** una fuente está deshabilitada
- **THEN** el watcher no la consulta
- **AND** conserva su último snapshot

### Requirement: Detección por hash y snapshot

El watcher SHALL calcular un hash del contenido y SHALL compararlo con el último snapshot. Si no cambió, no SHALL crear un evento. Si cambió, SHALL guardar el nuevo snapshot y crear un evento con hash anterior, hash nuevo y un resumen del diff.

#### Scenario: Sin cambios

- **WHEN** el contenido es idéntico al último snapshot
- **THEN** no se crea un evento
- **AND** se actualiza la fecha de revisión

#### Scenario: Contenido nuevo

- **WHEN** el hash cambia
- **THEN** se guarda el snapshot y se crea un evento
- **AND** el evento incluye un resumen legible

### Requirement: Consulta de eventos y estado

La API SHALL exponer los eventos detectados ordenados por fecha descendente y el estado de cada fuente, incluyendo última revisión, último cambio y último error.

#### Scenario: Eventos recientes

- **WHEN** se consultan los eventos
- **THEN** la API devuelve una página con fuente, fecha y resumen
- **AND** no expone el contenido completo si no se solicita

#### Scenario: Fuente con error

- **WHEN** la última consulta falló
- **THEN** el estado muestra el error y la fecha del intento
- **AND** los eventos anteriores se conservan

### Requirement: Ejecución manual y programada

El watcher SHALL poder ejecutarse bajo demanda y SHALL exponer un punto de entrada apto para cron o una tarea programada. La ejecución SHALL ser idempotente y no SHALL lanzar trabajos en segundo plano desde la API.

#### Scenario: Ejecución manual

- **WHEN** se invoca el chequeo manual
- **THEN** la API consulta las fuentes y devuelve el resumen
- **AND** no bloquea otras peticiones más de lo necesario

#### Scenario: Cron diario

- **WHEN** una tarea programada invoca el chequeo
- **THEN** se aplica la misma lógica y se registran los cambios

### Requirement: Errores y límites de red

El watcher SHALL usar timeout, user-agent identificable y SHALL respetar ETag/Last-Modified cuando la fuente lo permita. Un error de red SHALL registrarse sin borrar snapshots ni eventos.

#### Scenario: Timeout

- **WHEN** la fuente no responde a tiempo
- **THEN** se registra el error
- **AND** el watcher continúa con la siguiente fuente

#### Scenario: Respuesta 304

- **WHEN** la fuente responde `304 Not Modified`
- **THEN** no se descarga contenido ni se crea un evento
- **AND** se actualiza la fecha de revisión

### Requirement: Sin aplicación automática

El watcher SHALL limitarse a detectar y registrar cambios. No SHALL modificar el adaptador, las herramientas ni la configuración de COROS por sí solo.

#### Scenario: Cambio detectado

- **WHEN** aparece una herramienta nueva en el changelog
- **THEN** se crea un evento para revisión humana
- **AND** la integración permanece sin cambios
