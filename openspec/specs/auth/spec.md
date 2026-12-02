# auth Specification

## Purpose
Autenticar a un único dueño con OTP por email, mantener una sesión de 30 días y
proteger la API sin construir multiusuario.

## Requirements

### Requirement: Solicitud y validación de OTP

La API SHALL solicitar un OTP a NoPass.me para el email del dueño y SHALL validarlo
contra el mismo proveedor. No SHALL almacenar el código OTP en la base ni en logs.

#### Scenario: Solicitar código

- **WHEN** el usuario pide un código
- **THEN** la API llama a NoPass `verify/init` con el email configurado
- **AND** responde de forma genérica sin revelar el código

#### Scenario: Código válido

- **WHEN** el usuario envía un código válido
- **THEN** NoPass `verify/validate` responde `success=true`
- **AND** la API crea una sesión

#### Scenario: Código inválido

- **WHEN** el código es incorrecto o expiró
- **THEN** la API responde `401`
- **AND** no crea sesión

#### Scenario: NoPass no disponible

- **WHEN** NoPass falla o no está configurado
- **THEN** la API responde `503` con un mensaje comprensible
- **AND** no crea sesión

### Requirement: Sesión de 30 días

La API SHALL crear una sesión persistida con token aleatorio hasheado y vencimiento
de 30 días. SHALL entregar una cookie HttpOnly, Secure en producción y SameSite=Lax.
El logout SHALL revocar la sesión.

#### Scenario: Crear sesión

- **WHEN** el OTP es válido
- **THEN** se guarda el hash del token con vencimiento a 30 días
- **AND** se envía la cookie de sesión

#### Scenario: Consultar sesión

- **WHEN** el cliente consulta `/auth/session`
- **THEN** la API indica autenticado y vencimiento
- **AND** no devuelve el token

#### Scenario: Logout

- **WHEN** el usuario cierra sesión
- **THEN** la sesión se marca revocada
- **AND** la cookie deja de ser válida

#### Scenario: Sesión vencida

- **WHEN** el token supera los 30 días
- **THEN** la API responde `401`
- **AND** la PWA vuelve al login

### Requirement: Protección de la API

Todos los endpoints SHALL requerir sesión válida salvo `/health`, las rutas de auth y
el bootstrap de dueño. La API SHALL responder `401` sin sesión y no SHALL aceptar
tokens por query string.

#### Scenario: Ruta protegida

- **WHEN** se llama un endpoint de datos sin cookie válida
- **THEN** la API responde `401`
- **AND** no devuelve datos

#### Scenario: CORS con credenciales

- **WHEN** la PWA llama a la API con cookies
- **THEN** CORS permite el origen configurado y credenciales
- **AND** no se usa `*` como origen

#### Scenario: Token no expuesto

- **WHEN** se inspeccionan respuestas y logs
- **THEN** no aparece el token de sesión ni el OTP

### Requirement: Bootstrap del dueño

La API SHALL usar `AUTH_EMAIL` si está configurado. Si no existe dueño, SHALL permitir
un bootstrap único con email y `AUTH_SETUP_TOKEN`; después del bootstrap SHALL rechazar
nuevos intentos de setup.

#### Scenario: Email en entorno

- **WHEN** `AUTH_EMAIL` está definido
- **THEN** solo ese email puede solicitar OTP
- **AND** el bootstrap queda deshabilitado

#### Scenario: Primer acceso

- **WHEN** no hay dueño y se envía email con el token de setup correcto
- **THEN** se guarda el email del dueño
- **AND** se envía el OTP a ese email

#### Scenario: Bootstrap cerrado

- **WHEN** ya existe un dueño
- **THEN** `/auth/setup` responde `409`
- **AND** no cambia el email

### Requirement: Rate limiting

La API SHALL limitar solicitudes de código y validaciones por email e IP. Al superar el
límite SHALL responder `429` y SHALL conservar el límite entre reinicios.

#### Scenario: Muchas solicitudes

- **WHEN** se piden códigos por encima del límite
- **THEN** la API responde `429`
- **AND** no llama a NoPass

#### Scenario: Muchos intentos inválidos

- **WHEN** se superan los intentos de validación
- **THEN** la API bloquea temporalmente
- **AND** registra el intento sin guardar el código

### Requirement: Proveedor de autenticación intercambiable

La solicitud y validación SHALL pasar por una interfaz de proveedor OTP. La
implementación inicial SHALL ser NoPass y SHALL permitir agregar IAM Authentico sin
cambiar la sesión ni la UI.

#### Scenario: NoPass

- **WHEN** se configura NoPass
- **THEN** el proveedor usa `NOPASSME_API_KEY` y `NOPASSME_API_URL`

#### Scenario: Futuro IAM

- **WHEN** se agregue IAM Authentico
- **THEN** puede implementar la misma interfaz
- **AND** la sesión local y las rutas de la PWA se mantienen
