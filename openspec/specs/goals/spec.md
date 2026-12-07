# goals Specification

## Purpose
Permitir definir un objetivo semanal de kilómetros de running y consultar el progreso de la semana actual y el resultado de la anterior.

## Requirements

### Requirement: Objetivo semanal configurable

La API SHALL exponer `GET /goals/weekly-running` y `PUT /goals/weekly-running`. El
objetivo SHALL expresarse en metros, ser mayor que cero y guardarse con la fecha de
inicio de la semana efectiva. Al cambiarlo en la misma semana SHALL actualizar el
objetivo vigente; en otra semana SHALL conservar el historial.

#### Scenario: Definir objetivo

- **WHEN** se envía un objetivo válido
- **THEN** la API lo guarda para la semana actual
- **AND** lo devuelve en la consulta

#### Scenario: Cambiar objetivo en la misma semana

- **WHEN** ya existe un objetivo para la semana actual y se envía otro
- **THEN** la API actualiza el existente
- **AND** no crea un duplicado

#### Scenario: Objetivo inválido

- **WHEN** se envía un objetivo de cero o negativo
- **THEN** la API responde `422`

### Requirement: Progreso lunes-domingo

La API SHALL calcular la distancia de running de la semana actual y la anterior con
semanas que empiezan el lunes y terminan el domingo. Solo SHALL sumar los deportes de
running (códigos 100–105) y SHALL devolver las fechas de cada semana.

#### Scenario: Semana con actividades

- **WHEN** existen actividades de running en la semana
- **THEN** la distancia acumulada incluye solo esas actividades
- **AND** la respuesta incluye `from` y `to` de la semana

#### Scenario: Semana anterior

- **WHEN** se consulta el objetivo
- **THEN** la respuesta incluye la distancia acumulada de la semana anterior
- **AND** esa semana va del lunes anterior al domingo anterior

#### Scenario: Sin actividades

- **WHEN** no hay actividades de running en una semana
- **THEN** la distancia acumulada es `0`

### Requirement: Sin objetivo definido

La consulta SHALL funcionar aunque no exista un objetivo. En ese caso el objetivo
SHALL ser `null` y las distancias de la semana actual y anterior SHALL seguir
calculándose.

#### Scenario: Primera consulta

- **WHEN** no existe ningún objetivo guardado
- **THEN** la API responde `200`
- **AND** `target_distance_meters` es `null`
- **AND** las distancias de las semanas se devuelven igualmente

### Requirement: Semana local del perfil

La API SHALL calcular la semana actual y la anterior con la fecha local del perfil, no
con la fecha UTC. Cuando no exista perfil SHALL usar la zona horaria por defecto.

#### Scenario: Domingo por la noche en Ecuador

- **WHEN** es domingo 6 de diciembre a las 20:07 en `America/Guayaquil`
- **AND** en UTC ya es lunes 7 de diciembre
- **THEN** la semana actual va del lunes 30 de noviembre al domingo 6 de diciembre
- **AND** no avanza a la semana del 7 al 13 de diciembre

#### Scenario: Sin perfil

- **WHEN** no existe perfil
- **THEN** se usa la zona horaria por defecto
- **AND** el cálculo de la semana no falla
