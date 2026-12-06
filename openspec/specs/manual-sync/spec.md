# manual-sync Specification

## Purpose
Permitir una sincronización manual completa con COROS para la beta, sin worker ni
reglas automáticas.

## Requirements

### Requirement: Sincronización manual completa

La API SHALL exponer una acción que sincronice en secuencia actividades con FIT y
detalle, salud y planes/calendario. El lookback de actividades y salud SHALL ser
configurable entre 1 y 90 días, con default 5. Planes/calendario SHALL mantener el
rango de hoy a +14 días. Un fallo en un ámbito, incluida la construcción de una
dependencia o una configuración inválida, no SHALL impedir los demás ni la respuesta
final.

#### Scenario: Sincronización correcta

- **WHEN** el usuario solicita sincronizar todo
- **THEN** se ejecutan actividades, salud y planes
- **AND** se devuelve el resultado de cada ámbito

#### Scenario: Lookback predeterminado

- **WHEN** la acción se ejecuta sin indicar días
- **THEN** actividades y salud usan 5 días de lookback
- **AND** planes/calendario cubren de hoy a +14 días

#### Scenario: Sincronización inicial

- **WHEN** la primera sincronización solicita 20 días
- **THEN** actividades y salud usan 20 días de lookback
- **AND** planes/calendario mantienen de hoy a +14 días

#### Scenario: Fallo parcial

- **WHEN** salud falla pero actividades y planes funcionan
- **THEN** actividades y planes se guardan
- **AND** el error de salud queda en el resultado

#### Scenario: Dependencia no disponible

- **WHEN** una dependencia de un ámbito no se puede construir o está mal configurada
- **THEN** la API no devuelve un `500` global
- **AND** ejecuta los ámbitos que no dependen de esa falla
- **AND** reporta el ámbito afectado como fallido u omitido

#### Scenario: COROS no conectado

- **WHEN** COROS no está conectado
- **THEN** la sincronización falla con un mensaje claro
- **AND** no se ejecutan ámbitos que dependan de COROS

#### Scenario: Sin automatización

- **WHEN** se ejecuta la sincronización
- **THEN** no se crea un worker ni se programa una ejecución futura
- **AND** la acción solo corre cuando el usuario la solicita

### Requirement: Resultado por ámbito

La respuesta SHALL indicar el estado y los contadores de cada ámbito: encontrados,
creados, actualizados, archivos y errores. Cada ámbito SHALL incluir un código y un
mensaje seguro cuando falla, y SHALL conservar sus advertencias cuando solo degrada una
función opcional. La UI SHALL poder mostrar un resumen comprensible sin exponer
excepciones internas ni secretos.

#### Scenario: Resultado completo

- **WHEN** terminan los tres ámbitos
- **THEN** la respuesta incluye un resultado por ámbito
- **AND** indica si el conjunto fue completo o parcial

#### Scenario: Ámbito omitido

- **WHEN** un ámbito no se ejecuta por un fallo previo
- **THEN** se marca como omitido
- **AND** no se presenta como exitoso

#### Scenario: Error accionable

- **WHEN** un ámbito falla
- **THEN** el resultado incluye un código estable y un mensaje comprensible
- **AND** no incluye el texto de la excepción interna ni datos sensibles

#### Scenario: Degradación no es fallo

- **WHEN** un ámbito completa su trabajo principal pero omite una función opcional
- **THEN** el ámbito se marca como completado
- **AND** sus advertencias explican qué se omitió

#### Scenario: Todos los ámbitos fallan

- **WHEN** actividades, salud y planes fallan
- **THEN** el estado global es `failed`
- **AND** se conserva el error de cada ámbito
