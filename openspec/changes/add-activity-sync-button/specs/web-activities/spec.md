# Spec Delta

## ADDED Requirements

### Requirement: Sincronización manual desde el listado

La ruta `/activities` SHALL ofrecer una acción **Sincronizar** en el encabezado. Al
activarla SHALL enviar `POST /integrations/coros/sync` con `days=7` e
`include_fit=true`, y SHALL mostrar carga, resultado o error sin perder el listado.
Al terminar con éxito SHALL reiniciar la paginación y recargar la primera página.

#### Scenario: Sincronización exitosa

- **WHEN** el usuario activa “Sincronizar”
- **THEN** la web envía `POST /integrations/coros/sync?days=7&include_fit=true`
- **AND** muestra cuántas actividades se encontraron, crearon y actualizaron
- **AND** recarga la primera página del listado

#### Scenario: Sin actividades nuevas

- **WHEN** COROS responde sin actividades nuevas
- **THEN** la web muestra el resultado con cero nuevas
- **AND** conserva el listado y la página actual reiniciada

#### Scenario: Error de sincronización

- **WHEN** la API responde con error, por ejemplo COROS no conectado o MCP caído
- **THEN** la web muestra el mensaje de la API
- **AND** conserva las actividades ya cargadas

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
