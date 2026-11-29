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

### Requirement: Inicio de autorización OAuth

La API SHALL exponer un endpoint de inicio que genere `state` y PKCE `S256`, y SHALL redirigir al `authorization_endpoint` de COROS con el `redirect_uri` configurado. El `state` SHALL persistirse del lado del servidor y SHALL tener vencimiento.

#### Scenario: Inicio de autorización

- **WHEN** el usuario solicita conectar su cuenta desde la PWA
- **THEN** la API responde con una redirección a COROS
- **AND** incluye `state`, `code_challenge` y el `redirect_uri` configurado

#### Scenario: State vencido o reutilizado

- **WHEN** el callback presenta un `state` que no existe o ya fue usado
- **THEN** la API rechaza la operación sin intercambiar el código
- **AND** redirige a la PWA con un error seguro

### Requirement: Registro DCR y reutilización del cliente

La API SHALL registrar el cliente mediante DCR si no existe información previa y SHALL persistir `client_id` y `client_secret`. En autorizaciones posteriores SHALL reutilizar el cliente registrado. Si el servidor no ofrece DCR, SHALL fallar con un mensaje accionable sobre pre-registro.

#### Scenario: Primer registro

- **WHEN** no hay cliente registrado y COROS anuncia `registration_endpoint`
- **THEN** la API registra el cliente y guarda su información
- **AND** continúa con la autorización

#### Scenario: Cliente existente

- **WHEN** ya hay un cliente registrado
- **THEN** la API lo reutiliza sin volver a registrarlo

#### Scenario: DCR no disponible

- **WHEN** COROS no anuncia registro dinámico
- **THEN** la API informa que se requiere un `client_id` pre-registrado
- **AND** no inicia el flujo OAuth

### Requirement: Callback HTTPS y validación de state

La API SHALL exponer un callback que valide el `state`, intercambie el código por tokens y persista la conexión. Los errores SHALL redirigir a la PWA con un código seguro, sin tokens ni detalles sensibles en la URL.

#### Scenario: Callback exitoso

- **WHEN** COROS redirige con un código válido y el `state` coincide
- **THEN** la API intercambia el código, guarda la conexión y redirige a la PWA con éxito

#### Scenario: Error de autorización

- **WHEN** el callback contiene `error` o el intercambio falla
- **THEN** la API no guarda tokens
- **AND** redirige a la PWA con un código de error seguro

### Requirement: Persistencia cifrada de la conexión

La API SHALL cifrar los tokens y la información sensible del cliente antes de guardarlos en PostgreSQL. La clave SHALL provenir de `TOKEN_ENCRYPTION_KEY`; la API SHALL fallar al arrancar si falta o es inválida. Los tokens SHALL permanecer disponibles tras reiniciar la API.

#### Scenario: Reinicio de la API

- **WHEN** la API se reinicia con una conexión guardada
- **THEN** puede reutilizar la sesión sin pedir un nuevo login

#### Scenario: Clave ausente

- **WHEN** falta `TOKEN_ENCRYPTION_KEY`
- **THEN** la API no arranca y reporta el error de configuración

### Requirement: Renovación y rotación del token

La API SHALL renovar el `access_token` antes de usarlo si está vencido o por vencer, SHALL persistir el `refresh_token` rotado y SHALL marcar la conexión como “requiere reconexión” si la renovación falla. Ningún valor de token SHALL aparecer en logs, respuestas de estado o mensajes de error.

#### Scenario: Renovación exitosa

- **WHEN** el token está por vencer y el `refresh_token` es válido
- **THEN** la API renueva la sesión y guarda el nuevo `refresh_token`

#### Scenario: Refresh revocado

- **WHEN** COROS rechaza el `refresh_token`
- **THEN** la API marca la conexión como “requiere reconexión”
- **AND** no reintenta en bucle ni expone el token

### Requirement: Estado de la conexión

La API SHALL exponer el estado de la conexión con `connected`, `needs_reauth`, `expires_at` y una etiqueta de cuenta o región. La respuesta SHALL excluir tokens, secretos y datos personales innecesarios.

#### Scenario: Conexión activa

- **WHEN** existe una conexión válida
- **THEN** el estado indica `connected: true` y la fecha de vencimiento

#### Scenario: Sin conexión

- **WHEN** no hay tokens guardados
- **THEN** el estado indica `connected: false`
- **AND** no devuelve error

### Requirement: Desconexión de COROS

La API SHALL permitir eliminar la conexión y SHALL borrar tokens e información del cliente. La operación SHALL ser idempotente y no SHALL borrar datos deportivos ya importados.

#### Scenario: Desconexión con conexión activa

- **WHEN** el usuario solicita desconectar COROS
- **THEN** la API borra tokens y cliente
- **AND** el estado pasa a `connected: false`

#### Scenario: Desconexión repetida

- **WHEN** se solicita desconectar sin conexión guardada
- **THEN** la API responde con éxito
- **AND** no modifica otros datos

### Requirement: Callback configurable por entorno

La API SHALL usar `COROS_CALLBACK_URL` como `redirect_uri`. En producción SHALL apuntar a `https://api.carlosencalada.dev/integrations/coros/callback`; en local SHALL permitir `http://localhost:8000/integrations/coros/callback`. Un valor ausente o inválido SHALL impedir el arranque.

#### Scenario: Configuración de producción

- **WHEN** la API arranca con el callback de producción
- **THEN** el flujo OAuth usa esa URL exacta como `redirect_uri`

#### Scenario: Configuración local

- **WHEN** la API arranca con el callback local
- **THEN** el flujo OAuth usa `localhost` y no requiere HTTPS
