# Spec Delta

## ADDED Requirements

### Requirement: Paginación de novedades

La vista SHALL mostrar como máximo cinco versiones por página y SHALL ofrecer navegación
entre páginas con anterior y siguiente. NO SHALL perder versiones al cambiar de página.

#### Scenario: Primera página

- **WHEN** hay más de cinco versiones
- **THEN** se muestran las cinco más recientes
- **AND** se indica la página actual y el total

#### Scenario: Página siguiente

- **WHEN** el usuario activa **Siguiente**
- **THEN** se muestran las siguientes cinco versiones
- **AND** el control se deshabilita en la última página

#### Scenario: Página anterior

- **WHEN** el usuario activa **Anterior**
- **THEN** vuelve a la página anterior

#### Scenario: Móvil

- **WHEN** la vista se revisa en 360 px
- **THEN** la paginación no se desborda
- **AND** los controles son operables por teclado
