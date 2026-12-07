# Spec Delta

## ADDED Requirements

### Requirement: Actualización de la PWA

La aplicación SHALL detectar una versión nueva del service worker y SHALL ofrecer una
acción explícita para actualizar sin seguir usando activos anteriores. El aviso SHALL
ser no bloqueante y NO SHALL recargar la pantalla sin consentimiento mientras haya un
formulario abierto.

#### Scenario: Nueva versión disponible

- **WHEN** se publica un build nuevo y el navegador detecta un service worker nuevo
- **THEN** la app muestra un aviso “Nueva versión disponible” con **Actualizar**
- **AND** no interrumpe el trabajo en curso

#### Scenario: Actualizar

- **WHEN** el usuario activa **Actualizar**
- **THEN** se activa el nuevo service worker y se recarga con los activos nuevos

#### Scenario: Sin versión nueva

- **WHEN** no hay un build nuevo
- **THEN** no se muestra el aviso de actualización

#### Scenario: Primera instalación

- **WHEN** la app se instala por primera vez
- **THEN** no se muestra el aviso de actualización

## REMOVED Requirements

### Requirement: Acciones flotantes

**Reason**: Las dos acciones flotantes solo mostraban “Próximamente” y no tenían una
función real; se retiran de la 1.0 para no ofrecer controles muertos.

**Migration**: No hay datos ni rutas que migrar. Las acciones de notas y planificación
volverán cuando exista la función correspondiente.
