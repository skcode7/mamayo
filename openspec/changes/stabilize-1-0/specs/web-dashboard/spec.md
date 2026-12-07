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

### Requirement: Inicio compacto

La pantalla inicial SHALL llamarse **Inicio**. SHALL mostrar el objetivo semanal, el
próximo workout, el ritmo promedio y el sueño promedio de los últimos 10 días, y una
tarjeta de última actividad con acceso al análisis. NO SHALL mostrar selectores 7/28/90,
texto “Periodo”, rango de fechas, tarjetas de actividades/distancia/duración/HRV/running
ni secciones de actividades o competencias recientes.

#### Scenario: Encabezado y sin selector

- **WHEN** el usuario abre la pantalla inicial
- **THEN** ve el título **Inicio**
- **AND** no ve los selectores 7/28/90 ni el texto “Periodo” con fechas

#### Scenario: Promedios de 10 días

- **WHEN** se cargan las métricas
- **THEN** el ritmo promedio y el sueño promedio usan los últimos 10 días
- **AND** la tarjeta de sueño indica ese periodo

#### Scenario: Tarjetas ocultas

- **WHEN** el usuario revisa Inicio
- **THEN** no ve las tarjetas de actividades, distancia, duración, HRV ni running
- **AND** ve el objetivo semanal, el próximo workout y la última actividad

#### Scenario: Última actividad

- **WHEN** existe una actividad reciente
- **THEN** la tarjeta muestra su deporte, fecha, distancia, duración y ritmo
- **AND** al activarla se abre el mismo diálogo de análisis del listado
- **AND** **Ver todas** navega al listado de actividades

#### Scenario: Sin actividad

- **WHEN** no hay actividades
- **THEN** la tarjeta muestra un estado vacío
- **AND** Inicio sigue disponible

#### Scenario: Actualizado

- **WHEN** el resumen ya se cargó
- **THEN** el texto “Actualizado…” aparece justo encima del footer

#### Scenario: Sin secciones recientes

- **WHEN** el usuario revisa Inicio
- **THEN** no ve las secciones de actividades ni competencias recientes
- **AND** Competencias está en el menú de usuario

#### Scenario: Menú en móvil

- **WHEN** Inicio se abre en 360 px
- **THEN** el icono del menú de usuario está en la esquina superior derecha

## REMOVED Requirements

### Requirement: Acciones flotantes

**Reason**: Las dos acciones flotantes solo mostraban “Próximamente” y no tenían una
función real; se retiran de la 1.0 para no ofrecer controles muertos.

**Migration**: No hay datos ni rutas que migrar. Las acciones de notas y planificación
volverán cuando exista la función correspondiente.

### Requirement: Periodo del resumen

**Reason**: La 1.0 fija los promedios en 10 días y elimina los selectores 7/28/90.

**Migration**: No hay datos que migrar; la UI usa un periodo fijo.

### Requirement: Secciones del dashboard

**Reason**: Se eliminan las secciones de actividades y competencias recientes para
compactar Inicio; el detalle vive en sus listados.

**Migration**: Las rutas `/activities` y `/competitions` siguen disponibles y se accede
a ellas desde Inicio y el menú de usuario.

### Requirement: Métricas clave del periodo

**Reason**: Se eliminan las tarjetas de actividades, distancia, duración, HRV y running;
el objetivo semanal ya muestra el total frente a la meta.

**Migration**: No hay datos que migrar. Se conservan ritmo, sueño, próximo workout y
última actividad.

### Requirement: Recarga desde el periodo activo

**Reason**: Sin selector de periodo, no hay una selección que recargar.

**Migration**: No hay datos que migrar; Inicio se recarga al abrir o reintentar.
