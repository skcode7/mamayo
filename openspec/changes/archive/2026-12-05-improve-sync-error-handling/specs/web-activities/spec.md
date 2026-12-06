# Spec Delta

## MODIFIED Requirements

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
