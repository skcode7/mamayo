# activities Specification

## Purpose
Mantener un historial propio de actividades deportivas normalizadas, deduplicadas y consultables, independiente de la disponibilidad de COROS.

## Requirements

### Requirement: Registro normalizado de actividad

La API SHALL persistir cada actividad con identificador externo, tipo de deporte, nombre de disciplina, fecha de inicio y fin, duración, distancia, ritmo promedio, frecuencia cardíaca, calorías, series, ubicación y origen. Los campos no disponibles SHALL quedar nulos.

#### Scenario: Actividad de running

- **WHEN** se importa una actividad con distancia y ritmo
- **THEN** se guardan duración, distancia y ritmo en unidades canónicas

#### Scenario: Actividad de fuerza

- **WHEN** se importa una actividad sin distancia
- **THEN** la actividad se guarda con distancia y ritmo nulos
- **AND** conserva las series y la duración

### Requirement: Deduplicación por identificador externo

La API SHALL usar el identificador externo y el tipo de deporte como clave única. Una nueva sincronización SHALL actualizar la actividad existente en lugar de crear un duplicado.

#### Scenario: Sincronización repetida

- **WHEN** se sincroniza dos veces el mismo rango
- **THEN** la segunda ejecución no crea actividades duplicadas
- **AND** actualiza los campos que hayan cambiado

#### Scenario: Identificador reutilizado con otro deporte

- **WHEN** el mismo identificador aparece con un tipo de deporte distinto
- **THEN** se trata como una actividad diferente

### Requirement: Consulta de historial

La API SHALL exponer las actividades ordenadas por fecha de inicio descendente, con paginación y filtros opcionales por rango de fechas y tipo de deporte. La respuesta SHALL excluir la respuesta cruda y cualquier token.

#### Scenario: Listado paginado

- **WHEN** se solicitan actividades con `limit` y `offset`
- **THEN** la API devuelve solo esa página y el total disponible

#### Scenario: Filtro por deporte

- **WHEN** se filtra por un tipo de deporte
- **THEN** solo se devuelven actividades de ese tipo

### Requirement: Procedencia y respuesta cruda

Cada actividad SHALL conservar una referencia al payload crudo de COROS que la originó. El payload SHALL guardarse completo y no SHALL exponerse en los endpoints públicos.

#### Scenario: Consulta de procedencia

- **WHEN** se inspecciona una actividad en la base
- **THEN** existe una referencia al payload crudo de la sincronización
- **AND** el endpoint de actividades no incluye ese payload

### Requirement: Disciplinas extensibles

La API SHALL almacenar el tipo de deporte como código y nombre, sin un enum cerrado. Agregar una disciplina nueva no SHALL requerir cambiar el esquema de actividades.

#### Scenario: Deporte no listado

- **WHEN** COROS devuelve un código de deporte no previsto
- **THEN** la actividad se guarda con ese código y su nombre
- **AND** no falla la sincronización

### Requirement: Disponibilidad de archivo FIT

La consulta de actividades SHALL indicar si existe un archivo FIT almacenado, sin exponer la clave S3, la URL firmada ni el contenido binario.

#### Scenario: Actividad con FIT

- **WHEN** la actividad tiene un archivo almacenado
- **THEN** la respuesta indica `has_fit_file: true`
- **AND** no incluye la clave S3 ni la URL

#### Scenario: Actividad sin FIT

- **WHEN** la actividad no tiene archivo almacenado
- **THEN** la respuesta indica `has_fit_file: false`
- **AND** no falla la consulta

### Requirement: Consulta individual de actividad

La API SHALL exponer `GET /activities/{id}` con los datos normalizados de la
actividad. La respuesta no SHALL incluir payloads crudos, claves S3 ni URLs firmadas.
Una actividad inexistente o eliminada SHALL responder `404`.

#### Scenario: Actividad existente

- **WHEN** se consulta una actividad activa por su id
- **THEN** la API devuelve sus datos normalizados
- **AND** omite `raw_payload_id`, `s3_key` y URLs firmadas

#### Scenario: Actividad eliminada

- **WHEN** se consulta una actividad con `deleted_at`
- **THEN** la API responde `404`

### Requirement: Edición protegida de actividades migradas

La API SHALL permitir editar una actividad con `PATCH /activities/{id}`. La edición
SHALL marcar la actividad con `manual_override` y la sincronización de COROS no SHALL
sobrescribir los campos editados. `external_id` y `sport_type` no SHALL modificarse.

#### Scenario: Editar datos

- **WHEN** se envía un cambio válido de nombre, ubicación, fecha, distancia, duración,
  FC o calorías
- **THEN** la API actualiza la actividad y la marca con `manual_override`
- **AND** el ritmo se recalcula si cambian distancia y duración

#### Scenario: Sincronización posterior

- **WHEN** COROS devuelve la misma actividad después de una edición
- **THEN** la sincronización conserva los valores editados
- **AND** no borra `manual_override`

#### Scenario: Campos inmutables

- **WHEN** se intenta cambiar `external_id` o `sport_type`
- **THEN** la API responde `422`

### Requirement: Borrado lógico de actividades

La API SHALL eliminar una actividad con `DELETE /activities/{id}` marcando
`deleted_at`, sin borrar la fila. La actividad eliminada no SHALL aparecer en el
listado ni en la consulta individual. La sincronización posterior SHALL conservar la
marca y no SHALL revivir la actividad.

#### Scenario: Eliminar actividad

- **WHEN** se elimina una actividad activa
- **THEN** la API responde `204`
- **AND** la actividad deja de aparecer en `GET /activities`

#### Scenario: Sincronización posterior a la eliminación

- **WHEN** COROS devuelve una actividad eliminada
- **THEN** la sincronización no limpia `deleted_at`
- **AND** la actividad sigue oculta

#### Scenario: Eliminar dos veces

- **WHEN** se elimina una actividad ya eliminada
- **THEN** la API responde `404`

### Requirement: Detalle de COROS por actividad

La API SHALL consultar las herramientas vigentes de detalle de actividad de COROS
(`queryActivitySummary` y/o `queryActivityDetail`) durante el sync para actividades sin
detalle y guardar en `activities.coros_detail` el esfuerzo percibido, carga, TE
aeróbico/anaeróbico, foco y performance cuando estén presentes. La consulta SHALL estar
acotada por sync y un fallo no SHALL abortar la sincronización.

#### Scenario: Detalle disponible

- **WHEN** COROS devuelve el detalle de una actividad
- **THEN** se guardan esfuerzo percibido, carga, TE aeróbico, TE anaeróbico, foco y
  performance
- **AND** los campos ausentes quedan nulos

#### Scenario: Actividad sin detalle

- **WHEN** la actividad todavía no tiene `coros_detail`
- **THEN** el prompt omite esfuerzo percibido y carga
- **AND** no inventa valores

#### Scenario: Falla de COROS

- **WHEN** la consulta de detalle falla para una actividad
- **THEN** se registra un aviso
- **AND** la actividad y el resto de la sincronización continúan

#### Scenario: Backfill de detalle

- **WHEN** se ejecuta el backfill de detalle
- **THEN** procesa actividades sin `coros_detail`
- **AND** informa cuántas se actualizaron y cuántas fallaron

#### Scenario: Detalle no expuesto

- **WHEN** se consulta una actividad o sus métricas
- **THEN** la respuesta no incluye el texto crudo del detalle de COROS
- **AND** solo usa los campos normalizados en el análisis
