# Spec Delta

## ADDED Requirements

### Requirement: Fecha local del resumen

El resumen SHALL usar la fecha local del perfil para el fin del periodo y para el
progreso semanal. NO SHALL usar la fecha UTC cuando difiera de la local.

#### Scenario: Cambio de día UTC

- **WHEN** en Ecuador es domingo 6 de diciembre a las 20:07
- **AND** en UTC ya es lunes 7 de diciembre
- **THEN** el periodo termina el 6 de diciembre
- **AND** el objetivo semanal corresponde a la semana del 30 de noviembre al 6 de diciembre
