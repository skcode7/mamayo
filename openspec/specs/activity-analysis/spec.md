# activity-analysis Specification

## Purpose
Generar un análisis textual de una actividad con IA a partir de sus datos y notas, conservando el resultado para consultarlo después.

## Requirements

### Requirement: Generar análisis de actividad

La API SHALL exponer `POST /activities/{id}/analysis` para generar un análisis con el
modelo de texto default. El prompt SHALL incluir datos de la actividad y sus notas.
La respuesta SHALL estar en español de Ecuador, ser breve y no SHALL presentar un
diagnóstico médico.

#### Scenario: Análisis exitoso

- **WHEN** la actividad existe y el modelo está configurado
- **THEN** la API genera el análisis y lo guarda
- **AND** devuelve el texto y el modelo utilizado

#### Scenario: Actividad eliminada

- **WHEN** la actividad está eliminada
- **THEN** la API responde `404`
- **AND** no llama al proveedor

#### Scenario: Sin configuración

- **WHEN** no hay modelo default habilitado o falta la clave del proveedor
- **THEN** la API responde `503`
- **AND** no crea un análisis vacío

#### Scenario: Error del proveedor

- **WHEN** el proveedor falla o no responde a tiempo
- **THEN** la API responde `502`
- **AND** conserva un registro fallido con el error

### Requirement: Consultar el último análisis

La API SHALL exponer `GET /activities/{id}/analysis` y devolver el análisis más
reciente de la actividad activa, con su estado, modelo, contenido, error y uso de
tokens.

#### Scenario: Análisis existente

- **WHEN** la actividad tiene análisis
- **THEN** la API devuelve el más reciente

#### Scenario: Sin análisis

- **WHEN** la actividad no tiene análisis
- **THEN** la API responde `404`

### Requirement: Prompt con retroalimentación separada

El prompt de análisis SHALL separar la intención declarada y la retroalimentación del
usuario. En fuerza, SHALL incluir una sección de retroalimentación por ejercicio cuando
exista. Cuando no existan notas de un tipo, SHALL indicarlo y no inventar contenido.

#### Scenario: Retroalimentación completa

- **WHEN** la actividad tiene intención, retroalimentación de sesión y
  retroalimentación por ejercicio
- **THEN** el prompt muestra cada una en su sección
- **AND** la retroalimentación por ejercicio aparece en una sección justo después de la
  tabla de ejercicios, con el nombre de cada ejercicio

#### Scenario: Sin retroalimentación

- **WHEN** la actividad no tiene notas de retroalimentación
- **THEN** el prompt indica que no hay retroalimentación del usuario
- **AND** no supone un juicio sobre la sesión

#### Scenario: Recomendación con retroalimentación

- **WHEN** existe retroalimentación por ejercicio
- **THEN** la recomendación para la próxima sesión puede considerarla
- **AND** no propone cargas ni ejercicios que no estén en los datos

### Requirement: Contexto de segmentos y FC en el prompt

El prompt de análisis SHALL incluir las fases planificadas y los laps medidos cuando
existan, y el detalle de FC cuando el deporte solo aporte esa información. Los datos
ausentes SHALL omitirse o marcarse como ausentes, sin inventar distancia, ritmo, fases ni
zonas. La retroalimentación por segmento SHALL incluirse junto al segmento que
corresponde.

#### Scenario: Running con fases planificadas

- **WHEN** la actividad tiene un workout compatible con fases
- **THEN** el prompt lista cada fase con su etiqueta, objetivo y métricas medidas si las
  hay
- **AND** no etiqueta laps por posición

#### Scenario: Running sin plan

- **WHEN** la actividad no tiene workout compatible
- **THEN** el prompt lista los laps medidos
- **AND** no inventa calentamiento ni enfriamiento

#### Scenario: Gym cardio con FC

- **WHEN** la actividad es gym cardio y tiene FC por minuto
- **THEN** el prompt incluye resumen, buckets y zonas disponibles
- **AND** indica que no hay distancia ni ritmo en lugar de inventarlos

#### Scenario: Retroalimentación por segmento

- **WHEN** existe retroalimentación para una fase o un lap
- **THEN** el prompt la muestra junto a ese segmento
- **AND** no la atribuye a otro segmento

#### Scenario: Datos ausentes

- **WHEN** faltan FC, fases o laps
- **THEN** el prompt omite esos bloques o los marca como ausentes
- **AND** no completa valores estimados
