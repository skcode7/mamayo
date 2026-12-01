# Spec Delta

## Purpose

Ofrecer un listado interno de competencias para revisar el historial completo sin salir de la plataforma.

## ADDED Requirements

### Requirement: Listado de competencias

La ruta `/competitions` SHALL consultar `GET /competitions` y mostrar hasta 100
competencias ordenadas por fecha descendente. Cada fila SHALL mostrar fecha, nombre,
disciplina, distancia, tiempo oficial y ritmo. La página SHALL incluir un enlace de
vuelta al dashboard.

#### Scenario: Listado con datos

- **WHEN** la API devuelve competencias
- **THEN** la página muestra las filas con sus datos principales
- **AND** respeta el orden por fecha descendente de la API

#### Scenario: Sin competencias

- **WHEN** la API devuelve una lista vacía
- **THEN** la página muestra un mensaje de historial vacío
- **AND** no muestra un error

#### Scenario: Error de red

- **WHEN** la consulta falla
- **THEN** la página muestra un mensaje comprensible
- **AND** ofrece reintentar

#### Scenario: Volver al dashboard

- **WHEN** el usuario activa el enlace de vuelta
- **THEN** navega a la pantalla principal
