# Spec Delta

## ADDED Requirements

### Requirement: Recarga desde el periodo activo

El dashboard SHALL recargar los datos locales cuando el usuario pulsa el periodo ya
seleccionado. No SHALL mostrar un botón separado de recarga ni sincronizar con COROS;
la sincronización manual SHALL vivir en `/activities`.

#### Scenario: Periodo activo

- **WHEN** el usuario pulsa el periodo que ya está seleccionado
- **THEN** la web vuelve a consultar `GET /dashboard/summary` con ese periodo
- **AND** no envía ninguna solicitud de sincronización a COROS

#### Scenario: Cambio de periodo

- **WHEN** el usuario elige otro periodo
- **THEN** la web actualiza la selección y consulta el resumen
- **AND** el nuevo periodo queda activo para recargar con otro toque

#### Scenario: Sin botón de recarga

- **WHEN** el usuario ve el encabezado del dashboard
- **THEN** no aparece un botón “Recargar” ni “Actualizar”
- **AND** el selector de periodo sigue disponible

#### Scenario: Sincronización desde actividades

- **WHEN** el usuario necesita traer actividades nuevas de COROS
- **THEN** el dashboard lo remite a `/activities`
- **AND** no ejecuta la sincronización desde el home
