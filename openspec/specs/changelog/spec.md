# changelog Specification

## Purpose

Mantener un historial versionado y legible de la evolución del producto, con una
fuente única en Markdown de la que se derive el contenido que consume la PWA.

## Requirements

### Requirement: Fuente única del historial

El repositorio SHALL mantener `CHANGELOG.md` en la raíz como fuente única del
historial del producto. El archivo SHALL escribirse en español y SHALL usar el
formato Keep a Changelog: un encabezado `## [<versión>] - <fecha>` por versión y
secciones `### Agregado`, `### Cambiado`, `### Corregido`, `### Eliminado` o
`### Seguridad` con ítems en viñetas.

#### Scenario: Estructura válida

- **WHEN** se lee `CHANGELOG.md`
- **THEN** cada versión tiene encabezado con versión y fecha en formato `YYYY-MM-DD`
- **AND** cada sección usa uno de los nombres permitidos con ítems en viñetas

#### Scenario: Contenido no permitido

- **WHEN** una versión usa un encabezado de sección distinto de los permitidos
- **THEN** la validación del historial falla
- **AND** el mensaje indica el archivo, la versión y la sección inválida

### Requirement: Versionado y orden

Las versiones SHALL seguir SemVer `0.x` mientras el producto no llegue a una versión
estable. Las versiones SHALL aparecer de la más reciente a la más antigua, sin
duplicados y con fechas no crecientes.

#### Scenario: Orden correcto

- **WHEN** la versión más reciente se agrega al inicio del archivo
- **THEN** el historial sigue ordenado de más reciente a más antiguo
- **AND** cada versión aparece una sola vez

#### Scenario: Versión duplicada

- **WHEN** dos entradas repiten el mismo número de versión
- **THEN** la validación falla con un mensaje que nombra la versión duplicada

#### Scenario: Versiones retroactivas

- **WHEN** se consulta el historial reconstruido
- **THEN** contiene las versiones 0.1.0 a 0.5.0 agrupadas por tema
- **AND** cada una resume los changes archivados que le corresponden

### Requirement: Trazabilidad al change de origen

Cada ítem del historial SHALL poder indicar el change de OpenSpec que lo originó
mediante el sufijo `` (`change: <nombre-del-change>`) ``. Los ítems sin change
asociado SHALL seguir siendo válidos.

#### Scenario: Ítem con change

- **WHEN** un ítem documenta un cambio planificado en OpenSpec
- **THEN** incluye el sufijo con el nombre del change
- **AND** la vista de Novedades lo muestra como referencia secundaria

#### Scenario: Ítem sin change

- **WHEN** un ítem documenta un ajuste sin change asociado
- **THEN** se escribe sin sufijo
- **AND** la validación no lo rechaza

### Requirement: Generación determinista del JSON

Un script sin dependencias externas SHALL convertir `CHANGELOG.md` en un JSON
consumible por la PWA. Para la misma entrada, el script SHALL producir exactamente el
mismo archivo, sin marcas de tiempo ni orden inestable, para que el diff sea legible.

#### Scenario: Generación reproducible

- **WHEN** se ejecuta la generación dos veces sin editar el Markdown
- **THEN** el archivo generado no cambia

#### Scenario: Esquema del JSON

- **WHEN** se inspecciona el JSON generado
- **THEN** incluye `schemaVersion` y una lista de versiones
- **AND** cada versión incluye número, fecha, secciones e ítems con su texto y change opcional

### Requirement: Verificación de frescura y cobertura

El script SHALL ofrecer un modo de verificación que falle sin escribir archivos cuando
el JSON versionado no coincide con el Markdown. La verificación SHALL fallar también
cuando un change archivado no esté referenciado en el historial.

#### Scenario: JSON desactualizado

- **WHEN** se edita `CHANGELOG.md` sin regenerar el JSON
- **THEN** la verificación falla
- **AND** el mensaje indica que se debe regenerar el archivo

#### Scenario: JSON al día

- **WHEN** el JSON corresponde al Markdown y todos los changes archivados están referenciados
- **THEN** la verificación termina sin errores y sin modificar archivos

#### Scenario: Change archivado sin entrada

- **WHEN** existe un change en `openspec/changes/archive/` sin referencia en el historial
- **THEN** la verificación falla con el nombre del change faltante
