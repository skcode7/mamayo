# Spec Delta

## ADDED Requirements

### Requirement: Contexto de segmentos y FC en el prompt

El prompt de análisis SHALL incluir las fases planificadas y los laps medidos cuando
existan, y el detalle de FC cuando el deporte solo aporte esa información. Los datos
ausentes SHALL omitirse o marcarse como ausentes, sin inventar distancia, ritmo, fases ni
zonas. La retroalimentación por segmento SHALL incluirse junto al segmento que
corresponde.

#### Scenario: Running con fases planificadas

- **WHEN** la actividad tiene un workout compatible con fases
- **THEN** el prompt lista cada fase con su etiqueta, objetivo y métricas medidas si las
  hay
- **AND** no etiqueta laps por posición

#### Scenario: Running sin plan

- **WHEN** la actividad no tiene workout compatible
- **THEN** el prompt lista los laps medidos
- **AND** no inventa calentamiento ni enfriamiento

#### Scenario: Gym cardio con FC

- **WHEN** la actividad es gym cardio y tiene FC por minuto
- **THEN** el prompt incluye resumen, buckets y zonas disponibles
- **AND** indica que no hay distancia ni ritmo en lugar de inventarlos

#### Scenario: Retroalimentación por segmento

- **WHEN** existe retroalimentación para una fase o un lap
- **THEN** el prompt la muestra junto a ese segmento
- **AND** no la atribuye a otro segmento

#### Scenario: Datos ausentes

- **WHEN** faltan FC, fases o laps
- **THEN** el prompt omite esos bloques o los marca como ausentes
- **AND** no completa valores estimados
