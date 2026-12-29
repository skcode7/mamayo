# Spec Delta

## Purpose

Mantiene una navegación interna reconocible para que el usuario pueda regresar a
Inicio desde las vistas de Mamayo.

## ADDED Requirements

### Requirement: Enlace uniforme para volver a Inicio

Las vistas internas autenticadas que ofrezcan navegación de regreso SHALL mostrar
**Volver a inicio** como texto del enlace y SHALL navegar a `/`.

#### Scenario: Regreso desde seguimiento de sesiones

- **WHEN** el usuario activa **Volver a inicio** en `/training-schedule`
- **THEN** la PWA navega a `/`

#### Scenario: Texto uniforme en vistas internas

- **WHEN** el usuario consulta una vista interna que ofrece regreso a Inicio
- **THEN** encuentra el mismo texto **Volver a inicio**
- **AND** puede activar el enlace con teclado
