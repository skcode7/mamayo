# Spec Delta

## MODIFIED Requirements

### Requirement: Importación desde COROS

La API SHALL consultar de `queryUserInfo` altura, peso, fecha de nacimiento, género y
nickname, y de `queryEvoLab` VO2max, threshold pace y predicciones.
La consulta SHALL devolver un borrador sin modificar el perfil. La API SHALL aplicar
solo los campos aceptados explícitamente por el usuario. Los campos ausentes SHALL
quedar nulos y el usuario SHALL poder editarlos.

#### Scenario: Consulta completa

- **WHEN** COROS devuelve perfil y fitness
- **THEN** la API devuelve altura, peso, nacimiento, género, nickname, VO2max y
  threshold pace como borrador
- **AND** no modifica el perfil ni guarda snapshots todavía

#### Scenario: Aplicar campos aceptados

- **WHEN** el usuario acepta uno o más campos del borrador
- **THEN** la API actualiza solo esos campos
- **AND** aceptar el peso agrega una medición
- **AND** aceptar la condición física agrega un snapshot
- **AND** los campos descartados no cambian

#### Scenario: Campo ausente

- **WHEN** COROS no devuelve un campo
- **THEN** queda nulo
- **AND** no se inventa un valor

#### Scenario: COROS no conectado

- **WHEN** la importación falla
- **THEN** la API lo indica
- **AND** el onboarding permite continuar con entrada manual
