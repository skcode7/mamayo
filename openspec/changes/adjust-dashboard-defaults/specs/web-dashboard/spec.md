# Spec Delta

## ADDED Requirements

### Requirement: Encabezados de listas sin subtítulos redundantes

Las tarjetas de actividades y competencias recientes no SHALL mostrar el subtítulo
“Las últimas tres, aunque estén fuera del periodo”. SHALL conservar el título, los
elementos y la acción “Ver todas”.

#### Scenario: Lista de actividades

- **WHEN** el usuario abre el dashboard
- **THEN** la tarjeta de actividades muestra el título y la lista
- **AND** no muestra el subtítulo redundante

#### Scenario: Lista de competencias

- **WHEN** el usuario abre el dashboard
- **THEN** la tarjeta de competencias muestra el título y la lista
- **AND** no muestra el subtítulo redundante

#### Scenario: Enlaces conservados

- **WHEN** el usuario activa “Ver todas”
- **THEN** navega a `/activities` o `/competitions`
- **AND** la cantidad de elementos no cambia

## MODIFIED Requirements

### Requirement: Periodo del resumen

La pantalla SHALL consultar `GET /dashboard/summary` al abrirse con un periodo
predeterminado de 7 días. SHALL permitir elegir 7, 28 o 90 días y SHALL volver a
consultar el resumen al cambiar la selección.

#### Scenario: Periodo predeterminado

- **WHEN** el usuario abre el dashboard
- **THEN** la aplicación consulta 7 días
- **AND** muestra el rango de fechas devuelto por la API

#### Scenario: Cambio de periodo

- **WHEN** el usuario elige 28 o 90 días
- **THEN** la aplicación consulta el nuevo periodo
- **AND** actualiza los totales y las listas sin recargar la página

#### Scenario: Periodo activo

- **WHEN** el usuario pulsa el periodo ya seleccionado
- **THEN** la aplicación vuelve a consultar ese periodo
- **AND** no cambia la selección
