# Spec Delta

## ADDED Requirements

### Requirement: Preferencias de entrenamiento

El perfil SHALL guardar preferencias de entrenamiento: días disponibles, duración
máxima por sesión, equipo disponible, deportes preferidos y restricciones o notas no
médicas. Las preferencias SHALL poder editarse desde `/profile` y SHALL exponerse en
`GET /profile`.

#### Scenario: Guardar preferencias

- **WHEN** el usuario guarda días, duración, equipo y deportes
- **THEN** la API los conserva en el perfil
- **AND** los devuelve en la siguiente consulta

#### Scenario: Días disponibles

- **WHEN** el usuario selecciona días de la semana
- **THEN** se guardan sin duplicados
- **AND** la UI los muestra seleccionados al recargar

#### Scenario: Duración inválida

- **WHEN** el usuario indica una duración menor a 1 o mayor a 300 minutos
- **THEN** la API responde `422`
- **AND** no guarda un valor fuera de rango

#### Scenario: Preferencias vacías

- **WHEN** el perfil no tiene preferencias
- **THEN** la API devuelve una estructura vacía o nula
- **AND** la UI permite completarlas después

#### Scenario: Notas no médicas

- **WHEN** el usuario escribe una restricción o nota
- **THEN** se conserva como texto libre
- **AND** el sistema no la interpreta como diagnóstico médico
