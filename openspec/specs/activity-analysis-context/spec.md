# activity-analysis-context Specification

## Purpose
Aportar al análisis el contexto de la semana, el historial reciente y la próxima
sesión, separando la lectura histórica de la actividad de la recomendación actual.

## Requirements

### Requirement: Contexto histórico de la semana

El prompt SHALL incluir el objetivo semanal de running y el progreso de la semana que
contiene la actividad, el resultado de la semana anterior y un resumen de las
actividades recientes anteriores a la sesión. Si no hay objetivo, SHALL indicarlo.

#### Scenario: Objetivo vigente en la semana de la actividad

- **WHEN** existe un objetivo para la semana de la actividad
- **THEN** el prompt muestra objetivo, acumulado, porcentaje y semana anterior
- **AND** usa ese contexto para la lectura histórica

#### Scenario: Sin objetivo en esa semana

- **WHEN** no existe un objetivo para la semana de la actividad
- **THEN** el prompt indica que no había objetivo
- **AND** no usa el objetivo actual como si hubiera estado vigente

#### Scenario: Historial reciente

- **WHEN** hay actividades en los 14 días anteriores
- **THEN** el prompt resume runs, fuerza y gym cardio
- **AND** incluye kilómetros y la última sesión de calidad

### Requirement: Contexto actual para la recomendación

El prompt SHALL incluir el objetivo de la semana actual, su progreso y la próxima
sesión desde hoy para la recomendación. SHALL etiquetar este bloque como contexto
actual, distinto del histórico.

#### Scenario: Semana actual con objetivo

- **WHEN** existe un objetivo para la semana actual
- **THEN** el prompt muestra acumulado, objetivo y porcentaje
- **AND** la recomendación puede ajustar volumen o intensidad

#### Scenario: Actividad antigua

- **WHEN** la actividad es de una semana anterior
- **THEN** la lectura histórica usa la semana de la actividad
- **AND** la recomendación usa la semana y la próxima sesión actuales

#### Scenario: Sin contexto actual

- **WHEN** no hay objetivo ni próxima sesión
- **THEN** el prompt lo indica
- **AND** no inventa un plan

### Requirement: Próxima sesión

El prompt SHALL incluir fecha, deporte, duración y nombre o descripción de la próxima
sesión cuando existan. Si solo hay un código o no hay detalle de ejercicios, SHALL
decirlo y no inventar el contenido.

#### Scenario: Próxima sesión de fuerza

- **WHEN** la próxima sesión es fuerza
- **THEN** el prompt muestra fecha, duración y que es fuerza
- **AND** no inventa ejercicios ni tren trabajado

#### Scenario: Próxima sesión de running

- **WHEN** la próxima sesión es running y tiene descripción
- **THEN** el prompt incluye el tipo de sesión y la duración
- **AND** la recomendación se ajusta a esa sesión

#### Scenario: Detalle no disponible

- **WHEN** el calendario solo trae un código
- **THEN** el prompt muestra el código y el deporte
- **AND** indica que no hay detalle de ejercicios

### Requirement: Separación entre lectura y recomendación

El prompt SHALL separar “Contexto histórico” y “Contexto actual”. La lectura de la
sesión SHALL usar la fecha de la actividad; la recomendación SHALL usar la fecha
actual. La respuesta SHALL dejar clara esa diferencia.

#### Scenario: Lectura histórica

- **WHEN** se analiza una actividad pasada
- **THEN** la sección de lectura usa el objetivo y el plan de esa semana
- **AND** no mezcla la semana actual en la explicación del pasado

#### Scenario: Recomendación actual

- **WHEN** se propone el siguiente paso
- **THEN** usa el objetivo, el historial y la próxima sesión actuales
- **AND** marca la recomendación como ajuste para hoy

### Requirement: Contexto insuficiente

Cuando falten objetivo, historial o próxima sesión, el prompt SHALL indicarlo y no
SHALL inventar sesiones, kilómetros ni ajustes.

#### Scenario: Sin plan

- **WHEN** no hay próxima sesión registrada
- **THEN** el prompt dice que no hay sesión planificada
- **AND** la recomendación se limita a lo que muestran los datos

#### Scenario: Sin historial

- **WHEN** no hay actividades recientes
- **THEN** el prompt lo indica
- **AND** no supone una carga previa

### Requirement: Próxima sesión actual no completada

El contexto actual del análisis SHALL usar la primera sesión planificada desde hoy
cuyo estado no sea `Completed`. La sesión histórica posterior a la actividad MAY
incluir sesiones completadas, porque forma parte de la lectura del pasado.

#### Scenario: Sesión de hoy completada

- **WHEN** la sesión planificada de hoy está completada
- **THEN** el prompt usa la siguiente sesión pendiente
- **AND** la recomendación no propone repetir la sesión ya hecha

#### Scenario: Sin sesión pendiente

- **WHEN** no hay sesiones pendientes desde hoy
- **THEN** el prompt dice que no hay sesión planificada
- **AND** no inventa un entrenamiento

#### Scenario: Lectura histórica

- **WHEN** se analiza una actividad pasada
- **THEN** la próxima sesión después de la actividad puede ser una sesión ya
  completada
- **AND** se usa solo para la lectura histórica, no para la recomendación actual
