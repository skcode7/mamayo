# workout-generation-context Specification

## Purpose

Reunir el contexto de perfil, carga y calendario que necesitará la generación de
workouts, distinguiendo datos medidos de datos ausentes.

## Requirements

### Requirement: Perfil y referencias de intensidad

El contexto SHALL incluir FC máxima, zonas de FC, peso actual y threshold pace cuando
existan. Los valores ausentes SHALL quedar nulos y NO SHALL inventarse.

#### Scenario: Perfil completo

- **WHEN** el perfil tiene FC máxima, zonas, peso y threshold pace
- **THEN** el contexto los incluye
- **AND** las zonas se presentan con sus rangos

#### Scenario: Perfil incompleto

- **WHEN** falta un dato del perfil
- **THEN** el contexto lo marca como ausente
- **AND** no asigna un valor por defecto

### Requirement: Carga agregada reciente

El contexto SHALL agregar las actividades de los últimos 7 y 14 días: sesiones por
deporte, kilómetros de running, carga de entrenamiento, TE aeróbico/anaeróbico, RPE y
días consecutivos de entrenamiento. Los valores ausentes SHALL ignorarse en los
totales y SHALL indicarse.

#### Scenario: Carga disponible

- **WHEN** existen actividades con carga y TE
- **THEN** el contexto suma la carga por ventana
- **AND** incluye sesiones, kilómetros y días consecutivos

#### Scenario: Carga parcial

- **WHEN** algunas actividades no tienen carga o TE
- **THEN** se suman solo las que tienen dato
- **AND** el contexto indica que hay valores ausentes

#### Scenario: Sin actividades

- **WHEN** no hay actividades en la ventana
- **THEN** los totales son cero
- **AND** el contexto lo indica sin inventar carga

### Requirement: Calendario próximo y huecos

El contexto SHALL incluir las sesiones planificadas de los próximos 7 días con fecha,
deporte, nombre, duración, estado y disponibilidad de estructura. SHALL identificar
días sin sesión como huecos libres.

#### Scenario: Sesiones próximas

- **WHEN** hay sesiones en los próximos 7 días
- **THEN** se listan ordenadas por fecha
- **AND** se indica si cada una tiene estructura detallada

#### Scenario: Huecos libres

- **WHEN** un día de los próximos 7 no tiene sesión
- **THEN** se marca como libre
- **AND** no se inventa un workout para ese día

#### Scenario: Sin plan

- **WHEN** no hay sesiones planificadas
- **THEN** todos los días se reportan sin sesión
- **AND** el contexto queda disponible para proponer un workout

### Requirement: Estructura ausente

El contexto SHALL indicar cuando una sesión planificada solo tiene deporte y duración.
En particular, la fuerza SHALL marcar que COROS no entrega ejercicios, series ni pesos.

#### Scenario: Fuerza sin detalle

- **WHEN** una sesión de fuerza no tiene estructura
- **THEN** el contexto dice que solo hay deporte, duración y estado
- **AND** no infiere ejercicios ni pesos

#### Scenario: Running con detalle

- **WHEN** una sesión de running trae estructura
- **THEN** el contexto incluye fases y objetivos disponibles
- **AND** conserva las unidades originales
