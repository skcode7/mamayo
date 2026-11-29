# integrations/coros-mcp Specification

## Purpose
Define el contrato de validación del acceso a COROS: descubrimiento OAuth, autorización, renovación de sesión, inventario de herramientas MCP y registro de la decisión que habilita o bloquea la integración.

## Requirements

### Requirement: Descubrimiento OAuth del servidor MCP

La sonda SHALL enviar una petición `initialize` sin autenticar, SHALL exigir una respuesta `401` con `WWW-Authenticate` y SHALL resolver los metadatos del recurso protegido y del servidor de autorización. El resumen SHALL incluir endpoints, métodos PKCE, grants y scopes disponibles.

#### Scenario: Descubrimiento exitoso

- **WHEN** la URL del MCP corresponde a la región de la cuenta y el servidor publica metadatos estándar
- **THEN** la sonda reporta `401`, los endpoints OAuth y las capacidades anunciadas
- **AND** guarda el detalle en `out/discovery.json`

#### Scenario: Metadatos ausentes

- **WHEN** el servidor no responde `401` o no publica metadatos del recurso protegido
- **THEN** la sonda termina con un error que indica revisar la URL o la región
- **AND** no inicia el flujo de autorización

### Requirement: Determinación de la vía de registro

La sonda SHALL identificar si el servidor acepta CIMD, registro dinámico de clientes (DCR) o si requiere un `client_id` pre-registrado. Cuando no haya una vía disponible, SHALL reportarlo como bloqueo y SHALL indicar que se solicite pre-registro a COROS.

#### Scenario: CIMD o DCR disponibles

- **WHEN** los metadatos anuncian `client_id_metadata_document_supported` o `registration_endpoint`
- **THEN** la sonda informa la vía detectada y continúa con el flujo correspondiente

#### Scenario: Sin vía de registro

- **WHEN** los metadatos no anuncian CIMD ni DCR
- **THEN** la sonda informa que se requiere pre-registro
- **AND** no intenta registrar un cliente

### Requirement: Autorización con PKCE y callback local

La sonda SHALL iniciar la autorización en el navegador, SHALL escuchar el callback en `localhost`, SHALL validar el parámetro `state` y SHALL intercambiar el código usando PKCE `S256`. Los tokens y la información del cliente SHALL persistirse en un archivo local con permisos restringidos.

#### Scenario: Login completado

- **WHEN** el usuario autoriza la aplicación y el callback devuelve un código válido
- **THEN** la sonda completa el intercambio y guarda la sesión local
- **AND** una ejecución posterior reutiliza la sesión sin pedir login de nuevo

#### Scenario: Callback con error

- **WHEN** el callback devuelve un error o un `state` que no coincide
- **THEN** la sonda termina con un mensaje que identifica la causa
- **AND** no guarda tokens

### Requirement: Renovación de la sesión

La sonda SHALL probar la renovación con el `refresh_token` almacenado y SHALL reportar el código HTTP, los campos recibidos, `expires_in` y si el token rota. Si el servidor no entrega `refresh_token`, SHALL reportar que se requiere reautenticación periódica.

#### Scenario: Renovación exitosa

- **WHEN** existe un `refresh_token` válido y el servidor acepta la renovación
- **THEN** la sonda reporta el resultado y guarda el token rotado si corresponde
- **AND** no imprime valores de tokens

#### Scenario: Sin refresh token

- **WHEN** la sesión guardada no contiene `refresh_token`
- **THEN** la sonda informa que la sesión caducará sin renovación
- **AND** la decisión queda marcada como "requiere flujo de reconexión"

### Requirement: Inventario de herramientas MCP

La sonda SHALL listar las herramientas expuestas por el servidor y SHALL guardar sus esquemas completos en `out/tools.json`. El reporte SHALL mostrar nombre y primera línea de descripción de cada herramienta sin asumir nombres de antemano.

#### Scenario: Herramientas disponibles

- **WHEN** la sesión está autenticada
- **THEN** la sonda guarda el inventario y muestra cuántas herramientas encontró

#### Scenario: Listado fallido

- **WHEN** el servidor rechaza la sesión o no devuelve herramientas
- **THEN** la sonda reporta el error sin continuar con llamadas de validación

### Requirement: Llamadas de validación de datos

La sonda SHALL permitir invocar una herramienta por nombre con argumentos JSON y SHALL guardar la respuesta cruda en `out/raw_<herramienta>.json`. La validación SHALL cubrir, cuando existan, actividades recientes, métricas diarias o históricas, archivos FIT o series detalladas y operaciones de escritura.

#### Scenario: Llamada de lectura exitosa

- **WHEN** se invoca una herramienta de lectura con argumentos válidos
- **THEN** la sonda muestra el contenido y guarda la respuesta cruda
- **AND** permite comparar los datos con la aplicación de COROS

#### Scenario: Herramienta inexistente o con error

- **WHEN** la herramienta no existe o devuelve `isError`
- **THEN** la sonda reporta el error y conserva la respuesta para diagnóstico

### Requirement: Registro de resultados y decisión

La sonda SHALL generar un registro con fecha, región o URL del MCP, versión del SDK, resultados de las fases de descubrimiento, login, renovación y herramientas, y la decisión habilitada. El registro SHALL excluir tokens y credenciales.

#### Scenario: Validación completa

- **WHEN** se completan todas las fases
- **THEN** el registro indica si se puede implementar el adaptador, si hace falta pre-registro, si se requiere reconexión o si debe ajustarse el alcance del Hito 1

#### Scenario: Validación incompleta

- **WHEN** una fase falla o no se ejecuta
- **THEN** el registro identifica la fase pendiente y no emite una decisión de continuar

### Requirement: Protección de secretos y datos personales

La sonda SHALL no imprimir tokens ni credenciales y SHALL mantener la sesión local y las respuestas crudas fuera de Git. El comando de reinicio SHALL borrar la sesión local sin afectar los resultados ya registrados.

#### Scenario: Reinicio de sesión

- **WHEN** se ejecuta el comando de reinicio
- **THEN** la sonda elimina el archivo de sesión local
- **AND** conserva `out/` para auditoría

#### Scenario: Revisión de salida

- **WHEN** se inspecciona cualquier salida de la sonda
- **THEN** no aparecen valores de `access_token` ni `refresh_token`
