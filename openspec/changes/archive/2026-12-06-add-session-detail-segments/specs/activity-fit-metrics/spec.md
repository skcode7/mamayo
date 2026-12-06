# Spec Delta

## ADDED Requirements

### Requirement: Serie de FC por minuto

El parser SHALL agregar los registros de FC en buckets de un minuto con cantidad de
muestras, promedio, mínimo y máximo. La serie SHALL guardarse con las métricas de la
actividad y SHALL quedar vacía si no hay FC. La serie NO SHALL guardar la frecuencia
segundo a segundo.

#### Scenario: Gym cardio con FC

- **WHEN** el FIT tiene registros de FC y no tiene distancia
- **THEN** se guardan los buckets por minuto con promedio, mínimo y máximo
- **AND** el resumen conserva la FC y no inventa distancia ni ritmo

#### Scenario: Running con FC

- **WHEN** el FIT de running tiene registros de FC
- **THEN** la serie se guarda junto con laps y splits
- **AND** no reemplaza las métricas existentes

#### Scenario: Sin FC

- **WHEN** el FIT no tiene registros de FC
- **THEN** la serie queda vacía
- **AND** el parseo no falla

## MODIFIED Requirements

### Requirement: Almacenamiento y backfill

La API SHALL guardar un registro por actividad con resumen, laps, sets, splits, bloques
explícitos, versión del parser y estado. Reparsear SHALL actualizar el registro. El sync
SHALL parsear el FIT descargado y el backfill SHALL procesar las actividades existentes.
Cuando la versión guardada sea anterior a la del parser, el sync o el backfill SHALL
reparsear el FIT aunque ya esté marcado como `parsed`.

#### Scenario: Sync con FIT nuevo

- **WHEN** se descarga un FIT
- **THEN** se parsea y se guarda su registro
- **AND** un error de parseo no aborta la sincronización

#### Scenario: Backfill

- **WHEN** se ejecuta el backfill
- **THEN** procesa actividades con FIT y sin métricas
- **AND** informa cuántas se parsearon, omitieron y fallaron

#### Scenario: Reparseo

- **WHEN** se vuelve a parsear una actividad
- **THEN** se actualiza el registro existente
- **AND** no se duplica

#### Scenario: Versión anterior del parser

- **WHEN** una actividad está `parsed` con una versión anterior
- **THEN** el sync o el backfill relee el FIT y actualiza sus métricas
- **AND** conserva la actividad aunque el reparseo falle

#### Scenario: FIT inválido

- **WHEN** el archivo no se puede leer
- **THEN** se registra el error sin borrar la actividad
- **AND** el análisis puede seguir con los datos básicos
