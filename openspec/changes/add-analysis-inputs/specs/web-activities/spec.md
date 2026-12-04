# Spec Delta

## ADDED Requirements

### Requirement: Pantalla de análisis con detalle de la sesión

La pantalla de análisis SHALL mostrar un campo de indicación adicional, la tabla de
ejercicios de fuerza, el campo de retroalimentación de la sesión y el último análisis. La
tabla SHALL mostrar ejercicio, series, repeticiones, peso, tiempo, descanso y FC, y SHALL
permitir escribir retroalimentación por fila.

#### Scenario: Generar con indicación

- **WHEN** el usuario escribe una indicación y pulsa **Generar análisis**
- **THEN** la app envía la indicación al análisis
- **AND** la nota de indicación aparece en la lista de notas de la actividad

#### Scenario: Retroalimentación por ejercicio

- **WHEN** el usuario escribe en la fila de un ejercicio y sale del campo
- **THEN** la app guarda la retroalimentación de esa clave
- **AND** muestra que se guardó sin recargar la pantalla

#### Scenario: Actividad sin detalle

- **WHEN** la actividad no tiene sets de fuerza parseados
- **THEN** la tabla muestra "sin detalle de series"
- **AND** los campos de texto siguen disponibles

#### Scenario: Móvil y escritorio

- **WHEN** la pantalla se revisa en 360 px y en escritorio
- **THEN** la tabla se muestra como tarjetas en móvil y como tabla en escritorio
- **AND** no hay desbordes horizontales
- **AND** los campos reciben foco visible y se operan con teclado
