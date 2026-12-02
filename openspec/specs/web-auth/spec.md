# web-auth Specification

## Purpose
Ofrecer login por OTP, control de sesión y logout en la PWA, con redirección clara
cuando la sesión falta o vence.

## Requirements

### Requirement: Página de login

La PWA SHALL exponer `/login` con un flujo de dos pasos: solicitar código y validar
código. Si el dueño no está configurado, SHALL mostrar el paso de bootstrap con email
y token de setup.

#### Scenario: Solicitar código

- **WHEN** el usuario abre `/login` sin bootstrap pendiente
- **THEN** ve la acción para enviar el código al email configurado
- **AND** no puede editar el email

#### Scenario: Validar código

- **WHEN** el usuario ingresa el código
- **THEN** la web envía `POST /auth/verify`
- **AND** al aceptar navega al dashboard o a la ruta solicitada

#### Scenario: Código inválido

- **WHEN** el código es incorrecto
- **THEN** muestra un error
- **AND** permite reintentar sin perder el email

#### Scenario: Bootstrap

- **WHEN** la API indica que no hay dueño
- **THEN** la web pide email y token de setup
- **AND** al completar envía el código

### Requirement: Control de sesión

La PWA SHALL consultar `/auth/session` al iniciar y SHALL redirigir a `/login` cuando
la respuesta sea `401`. Las rutas internas no SHALL mostrar datos si no hay sesión.

#### Scenario: Sesión válida

- **WHEN** la cookie de sesión es válida
- **THEN** la app muestra la ruta solicitada
- **AND** mantiene la sesión por 30 días

#### Scenario: Sin sesión

- **WHEN** no hay cookie o está vencida
- **THEN** redirige a `/login`
- **AND** conserva la ruta de destino para volver después

#### Scenario: Sesión vencida durante el uso

- **WHEN** una llamada devuelve `401`
- **THEN** la app limpia el estado y vuelve al login

### Requirement: Logout

La PWA SHALL ofrecer una acción de cerrar sesión que llame a `POST /auth/logout` y
vuelva a `/login`.

#### Scenario: Cerrar sesión

- **WHEN** el usuario activa Salir
- **THEN** la API revoca la sesión
- **AND** la app vuelve al login

#### Scenario: Sesión revocada

- **WHEN** la cookie antigua se reutiliza
- **THEN** la API responde `401`
- **AND** no se muestran datos

### Requirement: Estados y accesibilidad

El login SHALL mostrar carga, error, éxito y falta de conexión. SHALL ser operable por
teclado y no SHALL desbordarse en 360 px.

#### Scenario: Sin conexión

- **WHEN** el navegador no tiene red
- **THEN** el login explica que no puede enviar el código
- **AND** conserva el shell de la PWA

#### Scenario: Uso móvil

- **WHEN** el login se usa en 360 px
- **THEN** los campos y botones se apilan sin desbordes
- **AND** el foco es visible
