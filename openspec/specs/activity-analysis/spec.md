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
