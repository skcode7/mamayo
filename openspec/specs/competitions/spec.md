# competitions Specification

## Purpose
Mantener un historial propio de competencias y resultados oficiales para comparar el rendimiento real con objetivos, planes y actividades.

## Requirements

### Requirement: Registro de competencia

La API SHALL permitir registrar una competencia con fecha, nombre, disciplina, distancia, tiempo oficial, ritmo, puesto general, puesto de categoría, categoría, ubicación, URL oficial y notas. Los campos no disponibles SHALL quedar nulos.

#### Scenario: Competencia completa

- **WHEN** se registra una competencia con tiempo y distancia
- **THEN** la API guarda el tiempo en segundos y el ritmo en segundos por kilómetro
- **AND** calcula el ritmo si no se envía

#### Scenario: Competencia sin puesto

- **WHEN** se registra una competencia sin puesto oficial
- **THEN** la competencia se guarda con puesto nulo
- **AND** no falla la operación

### Requirement: Importación CSV histórica

La API SHALL importar un CSV con encabezados y SHALL validar cada fila. Las filas inválidas SHALL omitirse con un resumen de errores y las válidas SHALL importarse sin abortar el lote.

#### Scenario: Importación parcial

- **WHEN** el CSV contiene una fila con fecha inválida
- **THEN** la API importa las filas válidas
- **AND** devuelve el número de importadas y el detalle de las omitidas

#### Scenario: CSV vacío

- **WHEN** el archivo no contiene filas
- **THEN** la API responde con un resumen vacío
- **AND** no crea competencias

### Requirement: Deduplicación de competencias

La API SHALL usar fecha, nombre normalizado y distancia como clave lógica. Una importación repetida SHALL actualizar la competencia existente en lugar de crear un duplicado.

#### Scenario: Importación repetida

- **WHEN** se importa dos veces el mismo CSV
- **THEN** no se duplican competencias
- **AND** los campos cambiados se actualizan

### Requirement: Vínculo con actividad

La API SHALL permitir asociar una competencia con una actividad propia. El vínculo SHALL ser opcional y SHALL eliminarse si se borra la actividad, sin borrar la competencia.

#### Scenario: Actividad del mismo día

- **WHEN** se asocia una actividad compatible por fecha y disciplina
- **THEN** la competencia conserva la referencia
- **AND** la consulta puede mostrar ambos registros

#### Scenario: Actividad incompatible

- **WHEN** la actividad no coincide con la fecha o disciplina
- **THEN** la API rechaza el vínculo con un mensaje accionable

### Requirement: Consulta de competencias

La API SHALL listar competencias ordenadas por fecha descendente, con paginación y filtros por rango de fechas, disciplina y distancia. La respuesta SHALL excluir notas internas no solicitadas.

#### Scenario: Historial paginado

- **WHEN** se consultan competencias con `limit` y `offset`
- **THEN** la API devuelve esa página y el total

#### Scenario: Filtro por disciplina

- **WHEN** se filtra por disciplina
- **THEN** solo se devuelven competencias de esa disciplina
