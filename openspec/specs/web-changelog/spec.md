# web-changelog Specification

## Purpose

Permitir que la persona que usa la PWA consulte qué cambió en la plataforma y en qué
versión, desde una vista propia y también sin conexión.

## Requirements

### Requirement: Vista de Novedades

La PWA SHALL exponer la ruta `/novedades` con el historial completo, de la versión más
reciente a la más antigua. Cada versión SHALL mostrar número, fecha y sus secciones
con los ítems correspondientes.

#### Scenario: Historial disponible

- **WHEN** el usuario abre `/novedades`
- **THEN** ve las versiones ordenadas de más reciente a más antigua
- **AND** cada versión muestra su fecha y sus secciones

#### Scenario: Versión actual

- **WHEN** el usuario abre `/novedades`
- **THEN** el encabezado muestra el número de la versión más reciente
- **AND** el historial completo queda debajo

#### Scenario: Sin datos

- **WHEN** el historial no tiene versiones
- **THEN** la vista muestra un mensaje de vacío
- **AND** no muestra un error

#### Scenario: Volver

- **WHEN** el usuario abre `/novedades`
- **THEN** la acción “Volver” aparece en la zona derecha del encabezado
- **AND** navega al dashboard

### Requirement: Indicador de versión no leída

La entrada de Novedades en el menú de usuario SHALL mostrarse en negrita y SHALL
mostrar un indicador visible cuando la versión más reciente del historial sea mayor
que la última versión vista en ese dispositivo. Al abrir `/novedades` SHALL marcar la
versión actual como vista.

#### Scenario: Primera visita

- **WHEN** el dispositivo no registra una versión vista
- **THEN** la entrada del menú muestra el indicador

#### Scenario: Versión nueva

- **WHEN** el historial incluye una versión mayor que la última vista
- **THEN** la entrada del menú muestra el indicador

#### Scenario: Sin novedades pendientes

- **WHEN** la última versión vista coincide con la más reciente del historial
- **THEN** la entrada del menú no muestra el indicador

#### Scenario: Marcar como vista

- **WHEN** el usuario abre `/novedades`
- **THEN** la versión más reciente queda registrada como vista en ese dispositivo
- **AND** el indicador desaparece al volver al menú

#### Scenario: Alcance por dispositivo

- **WHEN** el usuario consulta el historial desde otro navegador o dispositivo
- **THEN** el estado de leído es independiente de los demás dispositivos

### Requirement: Funcionamiento sin conexión

La vista de Novedades SHALL funcionar sin conexión y sin la API, porque el historial
forma parte del bundle de la aplicación.

#### Scenario: Sin red

- **WHEN** el usuario abre `/novedades` sin conexión
- **THEN** el historial se muestra completo
- **AND** no aparece un error de red ni una pantalla en blanco

#### Scenario: Sin API

- **WHEN** la API no responde
- **THEN** la vista de Novedades sigue operativa
- **AND** no depende de ninguna petición al backend

### Requirement: Presentación adaptable y accesible

La vista SHALL ser mobile-first, SHALL adaptarse a escritorio y SHALL usar encabezados
semánticos, foco visible y controles operables por teclado.

#### Scenario: Móvil de 360 px

- **WHEN** la vista se abre en un ancho de 360 px
- **THEN** las versiones se apilan y el texto no se desborda horizontalmente

#### Scenario: Escritorio

- **WHEN** la vista se abre en escritorio
- **THEN** la jerarquía entre versión, sección e ítem se mantiene legible

#### Scenario: Teclado

- **WHEN** el usuario recorre la vista con Tab
- **THEN** el enlace de volver y la navegación reciben foco visible
- **AND** se pueden activar con Enter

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
