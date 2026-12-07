# Spec Delta

## ADDED Requirements

### Requirement: Accesos del menú de usuario

El menú SHALL incluir un acceso a **Competencias** además de las acciones actuales. El
ítem **Novedades** SHALL usar el mismo peso tipográfico que los demás ítems, sin negrita.

#### Scenario: Competencias

- **WHEN** el usuario activa **Competencias**
- **THEN** navega a `/competitions`
- **AND** el menú se cierra

#### Scenario: Novedades

- **WHEN** el menú de usuario se muestra
- **THEN** **Novedades** no aparece en negrita
