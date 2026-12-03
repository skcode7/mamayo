# manual-sync Specification

## Purpose
Permitir una sincronización manual completa con COROS para la beta, sin worker ni
reglas automáticas.

## Requirements

### Requirement: Sincronización manual completa

La API SHALL exponer una acción que sincronice en secuencia actividades con FIT y
detalle, salud y planes/calendario. El lookback de actividades y salud SHALL ser
configurable entre 1 y 90 días, con default 5. Planes/calendario SHALL mantener el
rango de hoy a +14 días. Un fallo en un ámbito no SHALL impedir los demás.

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
creados, actualizados, archivos y errores. La UI SHALL poder mostrar un resumen
comprensible.

#### Scenario: Resultado completo

- **WHEN** terminan los tres ámbitos
- **THEN** la respuesta incluye un resultado por ámbito
- **AND** indica si el conjunto fue completo o parcial

#### Scenario: Ámbito omitido

- **WHEN** un ámbito no se ejecuta por un fallo previo
- **THEN** se marca como omitido
- **AND** no se presenta como exitoso
