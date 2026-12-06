# activity-session-detail Specification

## Purpose

Reunir en una sola respuesta el detalle útil de una sesión —ejercicios de fuerza, fases
planificadas, laps medidos o frecuencia cardíaca— para mostrarlo y comentarlo en la
pantalla de análisis.

## Requirements

### Requirement: Detalle de sesión

La API SHALL exponer `GET /activities/{id}/session-detail` para una actividad activa.
La respuesta SHALL incluir el deporte, el origen del detalle (`planned`, `fit`,
`strength` o `none`), una lista de segmentos y, cuando exista, el detalle de frecuencia
cardíaca. Una actividad inexistente o eliminada SHALL responder `404`.

#### Scenario: Sesión de fuerza

- **WHEN** la actividad tiene sets de trabajo parseados
- **THEN** la respuesta devuelve los mismos ejercicios y métricas que la lista de
  ejercicios
- **AND** cada ejercicio incluye su retroalimentación guardada

#### Scenario: Sesión sin métricas

- **WHEN** la actividad no tiene métricas FIT parseadas ni plan compatible
- **THEN** la respuesta devuelve una lista de segmentos vacía
- **AND** responde `200` sin inventar datos

#### Scenario: Actividad inexistente

- **WHEN** el id no existe o la actividad está eliminada
- **THEN** la API responde `404`

### Requirement: Fases planificadas y laps medidos

Para running, trail y ciclismo, la API SHALL usar las fases del workout planificado
cuando exista una sesión compatible y SHALL usar los laps medidos cuando no la haya.
Las fases SHALL etiquetarse por su `sectionType` y objetivo, nunca por la posición del
lap. Los laps medidos SHALL mostrarse como laps, sin nombres de fase inventados.

#### Scenario: Workout planificado con fases

- **WHEN** el workout tiene secciones de calentamiento, entrenamiento y enfriamiento
- **THEN** cada sección se convierte en un segmento con su etiqueta y objetivo
- **AND** conserva distancia, tiempo o intensidad disponibles

#### Scenario: Sin workout compatible

- **WHEN** no hay un workout planificado que coincida con la actividad
- **THEN** se devuelven los laps medidos del FIT
- **AND** cada lap se etiqueta como lap, no como calentamiento o enfriamiento

#### Scenario: Grupo de intervalos

- **WHEN** el workout contiene un grupo de intervalos
- **THEN** el segmento indica las repeticiones y el objetivo de sus miembros
- **AND** no se expande en filas inventadas ni se etiqueta por posición

#### Scenario: Fases sin lap medido

- **WHEN** una fase planificada no tiene un lap que corresponda
- **THEN** el segmento conserva su objetivo
- **AND** sus métricas medidas quedan nulas, sin rellenarlas con otro lap

### Requirement: Correspondencia entre fases y laps

La API SHALL adjuntar métricas medidas a una fase solo cuando un lap del FIT corresponda
con su objetivo de distancia o tiempo dentro de una tolerancia razonable. La
correspondencia SHALL ser uno a uno y en orden. Los laps sin fase SHALL mostrarse como
laps medidos.

#### Scenario: Coincidencia por distancia

- **WHEN** una fase de 7 km y un lap medido de 7 km están dentro de la tolerancia
- **THEN** la fase incluye distancia, tiempo, ritmo y FC del lap
- **AND** el lap no se reutiliza para otra fase

#### Scenario: Coincidencia por tiempo

- **WHEN** una fase de 10 minutos coincide con un lap de 10 minutos
- **THEN** la fase incluye las métricas de ese lap
- **AND** no se asigna a una fase de distancia

#### Scenario: Sin coincidencia

- **WHEN** ningún lap cae dentro de la tolerancia de una fase
- **THEN** la fase queda sin métricas medidas
- **AND** el lap sobrante se lista como lap medido

### Requirement: Deporte compatible

La API SHALL buscar el workout planificado por la fecha local de la actividad y por un
deporte compatible. Si hay más de un workout compatible ese día, NO SHALL elegir uno al
azar: SHALL devolver los laps medidos.

#### Scenario: Un workout compatible

- **WHEN** hay exactamente un workout de running, trail o ciclismo en la fecha local
- **THEN** se usan sus fases

#### Scenario: Varios workouts compatibles

- **WHEN** hay dos o más workouts del mismo deporte en la misma fecha
- **THEN** no se elige ninguno
- **AND** se devuelven los laps medidos

#### Scenario: Deporte distinto

- **WHEN** el único workout del día es de otro deporte
- **THEN** no se usa como plan de la actividad
- **AND** se devuelven los laps medidos o una lista vacía

### Requirement: Frecuencia cardíaca detallada

La API SHALL incluir el resumen de FC, sus buckets por minuto y la distribución por zonas
cuando existan. Las zonas SHALL calcularse solo con la FC máxima del perfil; sin ella,
la distribución queda nula. Para gym cardio NO SHALL inventar distancia, ritmo ni
ejercicios.

#### Scenario: Gym cardio con FC

- **WHEN** el FIT tiene registros de FC y no tiene distancia
- **THEN** la respuesta incluye FC media, mínima, máxima y buckets por minuto
- **AND** no incluye distancia ni ritmo inventados

#### Scenario: Zonas con FC máxima

- **WHEN** el perfil tiene FC máxima
- **THEN** la respuesta incluye segundos y porcentaje por zona
- **AND** los buckets permiten ubicar cada minuto en una zona

#### Scenario: Sin FC máxima

- **WHEN** el perfil no tiene FC máxima
- **THEN** la respuesta conserva los buckets y el resumen de FC
- **AND** la distribución por zonas queda nula

#### Scenario: Sin registros de FC

- **WHEN** el FIT no tiene FC
- **THEN** el detalle de frecuencia cardíaca queda vacío
- **AND** el resto del detalle sigue disponible

### Requirement: Retroalimentación en el detalle

Cada segmento SHALL incluir la retroalimentación guardada que corresponda a su clave. La
retroalimentación por segmento SHALL usar las mismas reglas de longitud y de borrado que
la retroalimentación por ejercicio.

#### Scenario: Segmento con nota

- **WHEN** existe retroalimentación para la clave de un segmento
- **THEN** el segmento la devuelve en el detalle
- **AND** las claves de fases y laps no chocan con las de ejercicios

#### Scenario: Segmento sin nota

- **WHEN** no existe retroalimentación para la clave
- **THEN** el segmento devuelve la retroalimentación en nulo
- **AND** no inventa texto
