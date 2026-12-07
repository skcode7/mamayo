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

### Requirement: Notas funcionales en el listado

La acción de notas de `/activities` SHALL abrir un diálogo con las notas de la
actividad, permitir agregar una nota nueva, editar y borrar las existentes, y
actualizar el diálogo sin recargar la página.

#### Scenario: Agregar nota

- **WHEN** el usuario escribe una nota y guarda
- **THEN** la web envía `POST /activities/{id}/notes`
- **AND** la nota aparece en el diálogo

#### Scenario: Editar nota

- **WHEN** el usuario edita una nota y guarda
- **THEN** la web envía `PATCH /activities/{id}/notes/{note_id}`
- **AND** el texto actualizado aparece en el diálogo

#### Scenario: Borrar nota

- **WHEN** el usuario confirma el borrado de una nota
- **THEN** la web envía `DELETE /activities/{id}/notes/{note_id}`
- **AND** la nota desaparece

#### Scenario: Error de notas

- **WHEN** una operación de notas falla
- **THEN** el diálogo muestra un mensaje comprensible
- **AND** conserva las notas ya cargadas

### Requirement: Análisis IA funcional en el listado

La acción de IA de `/activities` SHALL abrir un diálogo que muestre el último
análisis, permita generar uno nuevo y muestre el estado de carga y los errores. No
SHALL iniciar el análisis automáticamente al abrir.

#### Scenario: Generar análisis

- **WHEN** el usuario activa “Generar análisis”
- **THEN** la web envía `POST /activities/{id}/analysis`
- **AND** muestra el resultado y el modelo utilizado

#### Scenario: Análisis existente

- **WHEN** el diálogo se abre y existe un análisis
- **THEN** muestra el último resultado guardado

#### Scenario: Error del análisis

- **WHEN** la generación falla
- **THEN** muestra el error sin cerrar el diálogo
- **AND** permite reintentar

#### Scenario: Acceso móvil

- **WHEN** el listado se usa en móvil
- **THEN** las acciones de notas y análisis son alcanzables por teclado
- **AND** sus diálogos no se desbordan horizontalmente

### Requirement: Sincronización manual desde el listado

La ruta `/activities` SHALL ofrecer una acción **Sincronizar** en el encabezado. Al
activarla SHALL enviar `POST /integrations/coros/sync` con `days=7` e
`include_fit=true`, y SHALL mostrar carga, resultado, advertencias o error sin perder
el listado. El mensaje SHALL usar el detalle seguro que devuelve la API y SHALL
distinguir un fallo de COROS, un fallo de S3/FIT y un error inesperado. Al terminar con
éxito SHALL reiniciar la paginación y recargar la primera página.

#### Scenario: Sincronización exitosa

- **WHEN** el usuario activa “Sincronizar”
- **THEN** la web envía `POST /integrations/coros/sync?days=7&include_fit=true`
- **AND** muestra cuántas actividades se encontraron, crearon y actualizaron
- **AND** recarga la primera página del listado

#### Scenario: Sin actividades nuevas

- **WHEN** COROS responde sin actividades nuevas
- **THEN** la web muestra el resultado con cero nuevas
- **AND** conserva el listado y la página actual reiniciada

#### Scenario: Sincronización con advertencias

- **WHEN** la sincronización importa actividades pero omite el FIT por S3
- **THEN** la web muestra un estado de advertencia, no de error
- **AND** explica que las actividades se actualizaron y que el FIT quedó pendiente
- **AND** conserva el listado

#### Scenario: Error de sincronización

- **WHEN** la API responde con error, por ejemplo COROS no conectado o MCP caído
- **THEN** la web muestra el mensaje de la API
- **AND** conserva las actividades ya cargadas

#### Scenario: Error de COROS

- **WHEN** la API responde que COROS no está conectado o que el MCP falló
- **THEN** la web muestra el mensaje accionable de la API
- **AND** no lo presenta como un problema de S3
- **AND** conserva las actividades ya cargadas

#### Scenario: Error de S3/FIT

- **WHEN** la API responde con un error de almacenamiento o configuración S3
- **THEN** la web muestra un mensaje que menciona S3 o FIT
- **AND** conserva las actividades ya cargadas
- **AND** permite reintentar sin recargar la página

#### Scenario: Error inesperado

- **WHEN** la API responde con un error no clasificado
- **THEN** la web muestra el mensaje seguro de la API
- **AND** no muestra un texto genérico que atribuya la falla a COROS

#### Scenario: Sincronización en curso

- **WHEN** el usuario activa “Sincronizar”
- **THEN** la acción queda deshabilitada y anuncia que está sincronizando
- **AND** no se envían solicitudes duplicadas hasta que termine

#### Scenario: Sin conexión

- **WHEN** el navegador está sin red
- **THEN** la acción no inicia la petición
- **AND** muestra un mensaje comprensible

#### Scenario: Acceso móvil y teclado

- **WHEN** la pantalla se usa en 360 px o con teclado
- **THEN** la acción permanece visible, recibe foco y se activa con Enter o Espacio
- **AND** el encabezado no se desborda horizontalmente

#### Scenario: Alcance de la sincronización

- **WHEN** el usuario activa “Sincronizar”
- **THEN** solo se sincronizan actividades
- **AND** no se solicitan sincronizaciones de salud ni de planes
### Requirement: Pantalla de análisis con detalle de la sesión

La pantalla de análisis SHALL mostrar el detalle de la sesión, el campo de
retroalimentación de la sesión y el último análisis. El detalle SHALL adaptarse al
deporte: ejercicios de fuerza, fases planificadas o laps medidos, y FC para gym cardio.
Cada fila o tarjeta SHALL permitir escribir retroalimentación por segmento.

#### Scenario: Retroalimentación por ejercicio

- **WHEN** el usuario escribe en la fila de un ejercicio y sale del campo
- **THEN** la app guarda la retroalimentación de esa clave
- **AND** muestra que se guardó sin recargar la pantalla

#### Scenario: Running con fases planificadas

- **WHEN** la actividad tiene un workout compatible con fases
- **THEN** la app muestra cada fase con su etiqueta, objetivo y métricas disponibles
- **AND** permite escribir retroalimentación por fase

#### Scenario: Running sin plan

- **WHEN** la actividad no tiene workout compatible pero tiene laps medidos
- **THEN** la app muestra los laps con distancia, tiempo, ritmo y FC
- **AND** permite escribir retroalimentación por lap

#### Scenario: Gym cardio

- **WHEN** la actividad es gym cardio y tiene FC detallada
- **THEN** la app muestra resumen de FC, distribución por zonas y buckets por minuto
- **AND** no muestra distancia ni ritmo inventados
- **AND** conserva la retroalimentación de la sesión

#### Scenario: Actividad sin detalle

- **WHEN** la actividad no tiene ejercicios, fases, laps ni FC detallada
- **THEN** la sección muestra un mensaje de “sin detalle de la sesión”
- **AND** el campo de retroalimentación de la sesión sigue disponible

#### Scenario: Error de carga del detalle

- **WHEN** falla la carga del detalle
- **THEN** la app muestra un mensaje comprensible
- **AND** conserva el diálogo y permite reintentar

#### Scenario: Móvil y escritorio

- **WHEN** la pantalla se revisa en 360 px y en escritorio
- **THEN** el detalle se muestra como tarjetas en móvil y como tabla en escritorio
- **AND** no hay desbordes horizontales
- **AND** los campos reciben foco visible y se operan con teclado

### Requirement: Controles del análisis

El diálogo de análisis SHALL agrupar **Cerrar** y **Generar/Regenerar análisis** en una
única fila al final. NO SHALL mostrar el encabezado “Último análisis”. El detalle por
minuto SHALL mostrarse en la zona horaria local del navegador. La retroalimentación
general SHALL guardarse al perder el foco, sin un botón de guardado.

#### Scenario: Acciones al final

- **WHEN** el usuario abre el análisis
- **THEN** **Cerrar** y **Generar/Regenerar análisis** están en una fila al final
- **AND** el encabezado “Último análisis” no aparece

#### Scenario: Hora local

- **WHEN** se muestra el detalle por minuto
- **THEN** las horas se convierten de UTC a la hora local del navegador

#### Scenario: Guardar al salir

- **WHEN** el usuario edita la retroalimentación general y sale del campo
- **THEN** la app la guarda sin pedir un botón
- **AND** muestra el estado de guardado
