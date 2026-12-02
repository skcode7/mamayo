# Spec Delta

## Purpose

Extraer del FIT las métricas relevantes de una actividad y su estructura, y usar un resumen acotado para enriquecer el análisis con IA.

## ADDED Requirements

### Requirement: Extracción de métricas FIT

La API SHALL parsear el FIT de una actividad y extraer al menos: FC media y máxima,
ritmo/velocidad media y máxima, desnivel positivo y negativo, cadencia media y máxima,
longitud de zancada, potencia media, temperatura, calorías, distancia y duración.

#### Scenario: FIT válido

- **WHEN** la actividad tiene un FIT disponible
- **THEN** el parser extrae las métricas del `session` y los `lap`
- **AND** guarda los valores normalizados

#### Scenario: FIT sin métricas opcionales

- **WHEN** el dispositivo no registra cadencia, potencia o zancada
- **THEN** esos campos quedan en `null`
- **AND** el parser no falla por campos ausentes

#### Scenario: FIT inválido

- **WHEN** el archivo no se puede leer
- **THEN** se registra el error sin borrar la actividad
- **AND** el análisis puede seguir con los datos básicos

### Requirement: Laps y estructura de sesión

El parser SHALL guardar los laps con distancia, duración, ritmo, FC, desnivel,
cadencia y potencia. Cuando los laps sigan un patrón manual de calentamiento y vuelta
a la calma, SHALL marcar la estructura; si no puede inferirla, SHALL indicarlo y no
inventar fases.

#### Scenario: Estructura detectable

- **WHEN** hay al menos tres laps y el primero y el último son mucho más cortos que el
  lap principal
- **THEN** se marcan como calentamiento, principal y vuelta a la calma

#### Scenario: Laps automáticos

- **WHEN** los laps son splits regulares
- **THEN** se listan como splits sin etiquetas de fase
- **AND** la estructura queda como no detectable

#### Scenario: Sin laps

- **WHEN** el FIT no contiene laps útiles
- **THEN** se conserva el resumen de sesión
- **AND** la estructura queda vacía

### Requirement: Almacenamiento y backfill

La API SHALL guardar un registro por actividad con resumen, laps, estructura, versión
del parser y estado. Reparsear SHALL actualizar el registro existente. La
sincronización SHALL intentar el parseo cuando descarga un FIT y SHALL ofrecer un
backfill para actividades existentes.

#### Scenario: Sync con FIT nuevo

- **WHEN** se descarga un FIT
- **THEN** se parsea y se guarda su registro
- **AND** un error de parseo no aborta la sincronización

#### Scenario: Backfill

- **WHEN** se ejecuta el backfill
- **THEN** procesa actividades con FIT y sin métricas
- **AND** informa cuántas se parsearon y cuántas fallaron

#### Scenario: Reparseo

- **WHEN** se vuelve a parsear una actividad
- **THEN** se actualiza el registro existente
- **AND** no se duplica

### Requirement: Consulta de métricas FIT

La API SHALL exponer `GET /activities/{id}/fit-metrics` con el resumen, los laps y la
estructura. No SHALL exponer series temporales completas, payloads crudos ni claves
S3.

#### Scenario: Métricas disponibles

- **WHEN** la actividad tiene métricas parseadas
- **THEN** se devuelve el resumen y hasta 20 laps

#### Scenario: Sin métricas

- **WHEN** la actividad no tiene FIT parseado o el parseo falló
- **THEN** la API responde `404` con un mensaje claro

### Requirement: Prompt enriquecido y acotado

El prompt de análisis SHALL incluir un bloque de métricas FIT cuando existan, con
resumen, estructura detectable y hasta 12 laps. Sin métricas, SHALL conservar el
prompt básico. No SHALL incluir series de cada registro ni calcular zonas sin perfil.

#### Scenario: Análisis con FIT

- **WHEN** la actividad tiene métricas
- **THEN** el prompt incluye FC, ritmo, desnivel, cadencia, zancada, potencia,
  temperatura, estructura y laps acotados

#### Scenario: Análisis sin FIT

- **WHEN** la actividad no tiene métricas
- **THEN** el prompt usa los datos básicos actuales
- **AND** no inventa métricas de dispositivo
