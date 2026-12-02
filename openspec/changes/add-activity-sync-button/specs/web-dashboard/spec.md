# Spec Delta

## ADDED Requirements

### Requirement: Recarga local separada de la sincronización

El dashboard SHALL rotular **Recargar** al control que vuelve a consultar los datos
locales de la API. Ese control no SHALL sincronizar con COROS ni descargar FIT. La
sincronización manual SHALL vivir en `/activities`.

#### Scenario: Recargar datos locales

- **WHEN** el usuario activa “Recargar” en el dashboard
- **THEN** la web vuelve a consultar `GET /dashboard/summary` con el periodo elegido
- **AND** no envía ninguna solicitud de sincronización a COROS

#### Scenario: Etiqueta clara

- **WHEN** el usuario ve el encabezado del dashboard
- **THEN** el control local dice “Recargar”
- **AND** no dice “Actualizar” ni “Sincronizar”

#### Scenario: Sincronización desde actividades

- **WHEN** el usuario necesita traer actividades nuevas de COROS
- **THEN** el dashboard lo remite a `/activities`
- **AND** no ejecuta la sincronización desde el home
