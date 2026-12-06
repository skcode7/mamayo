# Spec Delta

## MODIFIED Requirements

### Requirement: Pantalla de análisis con detalle de la sesión

La pantalla de análisis SHALL mostrar el detalle de la sesión, el campo de
retroalimentación de la sesión y el último análisis. El detalle SHALL adaptarse al
deporte: ejercicios de fuerza, fases planificadas o laps medidos, y FC para gym cardio.
Cada fila o tarjeta SHALL permitir escribir retroalimentación por segmento.

#### Scenario: Retroalimentación por ejercicio

- **WHEN** el usuario escribe en la fila de un ejercicio y sale del campo
- **THEN** la app guarda la retroalimentación de esa clave
- **AND** muestra que se guardó sin recargar la pantalla

#### Scenario: Running con fases planificadas

- **WHEN** la actividad tiene un workout compatible con fases
- **THEN** la app muestra cada fase con su etiqueta, objetivo y métricas disponibles
- **AND** permite escribir retroalimentación por fase

#### Scenario: Running sin plan

- **WHEN** la actividad no tiene workout compatible pero tiene laps medidos
- **THEN** la app muestra los laps con distancia, tiempo, ritmo y FC
- **AND** permite escribir retroalimentación por lap

#### Scenario: Gym cardio

- **WHEN** la actividad es gym cardio y tiene FC detallada
- **THEN** la app muestra resumen de FC, distribución por zonas y buckets por minuto
- **AND** no muestra distancia ni ritmo inventados
- **AND** conserva la retroalimentación de la sesión

#### Scenario: Actividad sin detalle

- **WHEN** la actividad no tiene ejercicios, fases, laps ni FC detallada
- **THEN** la sección muestra un mensaje de “sin detalle de la sesión”
- **AND** el campo de retroalimentación de la sesión sigue disponible

#### Scenario: Error de carga del detalle

- **WHEN** falla la carga del detalle
- **THEN** la app muestra un mensaje comprensible
- **AND** conserva el diálogo y permite reintentar

#### Scenario: Móvil y escritorio

- **WHEN** la pantalla se revisa en 360 px y en escritorio
- **THEN** el detalle se muestra como tarjetas en móvil y como tabla en escritorio
- **AND** no hay desbordes horizontales
- **AND** los campos reciben foco visible y se operan con teclado
