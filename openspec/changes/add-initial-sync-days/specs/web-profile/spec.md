# Spec Delta

## MODIFIED Requirements

### Requirement: Onboarding

La PWA SHALL mostrar `/onboarding` después del login cuando el perfil no esté
completo. SHALL permitir importar COROS, editar los datos, confirmar peso y zonas,
elegir los días de la primera sincronización con default 20, y guardar el perfil.
Al confirmar, SHALL ejecutar la sincronización total con esos días.

#### Scenario: Primer acceso

- **WHEN** el usuario inicia sesión sin perfil
- **THEN** la app redirige a `/onboarding`
- **AND** no muestra el dashboard

#### Scenario: Importar COROS

- **WHEN** el usuario activa importar
- **THEN** se prellenan los datos disponibles
- **AND** puede editar antes de guardar

#### Scenario: Días de sincronización inicial

- **WHEN** el usuario revisa el onboarding
- **THEN** ve un campo de días con default 20
- **AND** puede ajustarlo entre 1 y 90 antes de guardar

#### Scenario: Guardar

- **WHEN** el usuario completa los datos mínimos y confirma
- **THEN** la app guarda el onboarding
- **AND** ejecuta la sincronización total con los días elegidos
- **AND** muestra el progreso antes de navegar al dashboard

#### Scenario: Fallo de la primera sincronización

- **WHEN** el onboarding se guarda pero la sincronización falla
- **THEN** el perfil queda completo y el usuario puede entrar al dashboard
- **AND** puede reintentar la sincronización desde el menú de usuario

#### Scenario: Sin COROS

- **WHEN** la importación falla
- **THEN** la app permite entrada manual
- **AND** muestra el error sin bloquear

#### Scenario: Onboarding ya hecho

- **WHEN** el perfil está completo
- **THEN** `/onboarding` redirige al dashboard
