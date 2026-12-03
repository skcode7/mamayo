# Spec Delta

## MODIFIED Requirements

### Requirement: Atajos a COROS

La interfaz SHALL ofrecer atajos al dashboard y al calendario de COROS desde el menú
de usuario o desde las tarjetas correspondientes. Los atajos SHALL abrir en una
pestaña nueva con `rel="noopener noreferrer"`.

#### Scenario: Dashboard de COROS

- **WHEN** el usuario activa “Abrir COROS” en el menú de usuario
- **THEN** se abre `https://t.coros.com/admin/views/dash-board` en una pestaña nueva

#### Scenario: Calendario de COROS

- **WHEN** el usuario activa “Ver todos” en el próximo workout
- **THEN** se abre `https://t.coros.com/admin/views/schedule` en una pestaña nueva
