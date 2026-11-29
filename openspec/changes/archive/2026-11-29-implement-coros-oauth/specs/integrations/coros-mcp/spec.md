# Spec Delta

## ADDED Requirements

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
