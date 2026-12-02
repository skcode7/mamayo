# Proposal

## Why

La beta pública no puede seguir con la API abierta. Se necesita una autenticación
simple para un solo usuario, con sesión duradera y sin construir un sistema de
usuarios completo. NoPass.me permite enviar un OTP al email del dueño sin gestionar
códigos propios.

## What Changes

- Autenticación por OTP de 6 dígitos enviado con NoPass.me.
- Email del dueño configurado en `.env` (`AUTH_EMAIL`) o con un bootstrap único si la
  instancia todavía no tiene dueño.
- Sesión de 30 días con cookie HttpOnly, Secure en producción y SameSite=Lax.
- Sesiones persistidas con token hasheado en PostgreSQL; logout revoca la sesión.
- Protección de todos los endpoints salvo salud, auth y bootstrap.
- Límite de solicitudes de código e intentos de validación.
- Página `/login` y control de sesión en la PWA.
- Interfaz de proveedor de autenticación para conectar IAM Authentico después.
- Sin multiusuario, sin perfiles y sin onboarding de datos en este cambio.

## Capabilities

### New Capabilities

- `auth`: OTP, sesión, protección de API, bootstrap del dueño y rate limiting.
- `web-auth`: login, control de sesión, logout y redirección en la PWA.

## Impact

- Dependencia existente `httpx` para NoPass; sin nuevas dependencias.
- Migración para `auth_config`, `auth_session` y `auth_throttle`.
- Variables `AUTH_EMAIL`, `NOPASSME_API_KEY`, `NOPASSME_API_URL`,
  `AUTH_SESSION_DAYS` y `AUTH_SETUP_TOKEN`.
- Protección de routers y ajuste de CORS/credenciales.
- Nueva ruta `/login`, guard de sesión y logout.
- Tests del proveedor NoPass, servicio de auth, sesión, protección y rate limit.
- Documentación en `docs/auth.md`, `docs/web.md`, README y `.env.example`.
- Sin cambios en el análisis, el prompt, la sincronización manual ni la UI de perfil.
