# web-competitions Specification

## Purpose
Ofrecer un listado interno de competencias para revisar el historial completo sin salir de la plataforma.

## Requirements

### Requirement: Listado de competencias paginado

La ruta `/competitions` SHALL consultar `GET /competitions` con `limit` y `offset`, y
SHALL mostrar los resultados en una tabla con infinite scrolling y una acción “Cargar
más”. La página SHALL solicitar páginas sucesivas sin recargar y SHALL detener las
solicitudes al llegar al total. La página SHALL incluir un enlace de vuelta al
dashboard.

#### Scenario: Primera página

- **WHEN** el usuario abre `/competitions`
- **THEN** la página solicita `limit` con un tamaño de página y `offset=0`
- **AND** muestra las filas con fecha, nombre, disciplina, distancia, tiempo y ritmo

#### Scenario: Cargar más

- **WHEN** el usuario activa “Cargar más”
- **THEN** la página solicita la siguiente página con el offset acumulado
- **AND** agrega las filas sin duplicar las existentes

#### Scenario: Infinite scrolling

- **WHEN** el usuario llega al final de la tabla y todavía hay páginas
- **THEN** la página solicita la siguiente página automáticamente
- **AND** no repite solicitudes mientras una carga está en curso

#### Scenario: Fin del listado

- **WHEN** la cantidad cargada alcanza el total
- **THEN** la página oculta “Cargar más”
- **AND** deja de observar el final de la tabla

#### Scenario: Error en una página siguiente

- **WHEN** falla la carga de una página adicional
- **THEN** la página conserva las filas ya cargadas
- **AND** muestra un mensaje con reintento

#### Scenario: Sin competencias

- **WHEN** la API devuelve una lista vacía
- **THEN** la página muestra un mensaje de historial vacío
- **AND** no muestra un error

#### Scenario: Volver al dashboard

- **WHEN** el usuario activa el enlace de vuelta
- **THEN** navega a la pantalla principal
