# Spec Delta

## ADDED Requirements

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
