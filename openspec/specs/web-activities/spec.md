# web-activities Specification

## Purpose
Ofrecer un listado interno de las actividades migradas desde COROS, con paginación de servidor y puntos de entrada para notas y análisis con IA.

## Requirements

### Requirement: Listado de actividades paginado

La ruta `/activities` SHALL consultar `GET /activities` con `limit` y `offset`, y
SHALL mostrar los resultados en una tabla con infinite scrolling y una acción “Cargar
más”. La página SHALL solicitar páginas sucesivas sin recargar y SHALL detener las
solicitudes al llegar al total. La página SHALL incluir un enlace de vuelta al
dashboard.

#### Scenario: Primera página

- **WHEN** el usuario abre `/activities`
- **THEN** la página solicita `limit` con un tamaño de página y `offset=0`
- **AND** muestra fecha, deporte, distancia, duración, ritmo, FC y si tiene FIT

#### Scenario: Cargar más

- **WHEN** el usuario activa “Cargar más”
- **THEN** la página solicita la siguiente página con el offset acumulado
- **AND** agrega las filas sin duplicar las existentes

#### Scenario: Infinite scrolling

- **WHEN** el usuario llega al final de la tabla y todavía hay páginas
- **THEN** la página solicita la siguiente página automáticamente
- **AND** no repite solicitudes mientras una carga está en curso

#### Scenario: Fin del listado

- **WHEN** la cantidad cargada alcanza el total
- **THEN** la página oculta “Cargar más”
- **AND** deja de observar el final de la tabla

#### Scenario: Error en una página siguiente

- **WHEN** falla la carga de una página adicional
- **THEN** la página conserva las filas ya cargadas
- **AND** muestra un mensaje con reintento

#### Scenario: Sin actividades

- **WHEN** la API devuelve una lista vacía
- **THEN** la página muestra un mensaje de historial vacío
- **AND** no muestra un error

#### Scenario: Volver al dashboard

- **WHEN** el usuario activa el enlace de vuelta
- **THEN** navega a la pantalla principal

### Requirement: Acciones de notas y análisis con IA

Cada fila del listado SHALL ofrecer dos acciones: agregar notas y generar un análisis
con IA. En esta versión ambas SHALL mostrar un diálogo de “Próximamente” y no SHALL
grabar audio, guardar notas, enviar datos ni llamar a un proveedor de IA.

#### Scenario: Agregar notas

- **WHEN** el usuario activa la acción de notas en una actividad
- **THEN** se muestra un diálogo de “Próximamente” con el nombre de la actividad
- **AND** no se solicita micrófono ni se guarda información

#### Scenario: Análisis con IA

- **WHEN** el usuario activa la acción de IA en una actividad
- **THEN** se muestra un diálogo de “Próximamente”
- **AND** no se inicia ninguna llamada a un proveedor de IA

#### Scenario: Acceso por teclado

- **WHEN** el usuario recorre la tabla con Tab
- **THEN** las acciones reciben foco visible
- **AND** se pueden activar con Enter o Espacio

### Requirement: Gestión de actividades en el listado

La ruta `/activities` SHALL ofrecer acciones de editar y eliminar por actividad. La
edición SHALL abrir un formulario con los campos permitidos y la eliminación SHALL
pedir confirmación. Después de guardar o eliminar, el listado SHALL actualizarse sin
recargar la página.

#### Scenario: Editar actividad

- **WHEN** el usuario guarda cambios válidos
- **THEN** la web envía `PATCH /activities/{id}`
- **AND** el listado refleja los nuevos valores

#### Scenario: Cancelar edición

- **WHEN** el usuario cierra el formulario sin guardar
- **THEN** no se envía ninguna petición
- **AND** la actividad conserva sus valores

#### Scenario: Eliminar actividad

- **WHEN** el usuario confirma la eliminación
- **THEN** la web envía `DELETE /activities/{id}`
- **AND** la actividad desaparece del listado

#### Scenario: Cancelar eliminación

- **WHEN** el usuario cancela la confirmación
- **THEN** no se envía ninguna petición

#### Scenario: Acceso móvil

- **WHEN** el listado se usa en móvil
- **THEN** las acciones de editar y eliminar son alcanzables por teclado
- **AND** tienen nombres accesibles
