# Design

## Context

La API no tiene autenticación. Para la beta pública hace falta una barrera simple para
un solo dueño. NoPass.me envía y valida OTP por email; no necesitamos generar ni
guardar códigos.

NoPass API:

```http
POST https://api.nopass.me/v1/verify/init
X-Api-Key: NOPASSME_API_KEY

{"target":"...","target_type":"email","subject":"...","content":"...%code%...","expires_in":600}
```

```http
POST https://api.nopass.me/v1/verify/validate

{"target":"...","target_type":"email","code":123456}
```

La clave ya está en `.env` como `NOPASSME_API_KEY`.

## Goals / Non-Goals

**Goals:**

- Login por OTP para un solo dueño.
- Sesión de 30 días.
- Proteger todos los datos.
- Bootstrap seguro del email del dueño.
- Rate limiting y logout.
- Interfaz de proveedor para IAM futuro.

**Non-Goals:**

- Multiusuario, roles o permisos.
- Perfil, onboarding de datos o mediciones.
- Recuperación de cuenta compleja.
- Passkeys, contraseñas o 2FA adicional.
- Cambiar la sincronización o el análisis.

## Decisions

### Proveedor OTP

Se define `OtpProvider` con `request_code(email)` y `validate_code(email, code)`.
`NopassOtpProvider` usa `httpx` con `X-Api-Key`, `NOPASSME_API_URL` y
`NOPASSME_API_KEY`.

- Código válido: NoPass responde `success=true`.
- Código inválido o vencido: `401`.
- NoPass caído o mal configurado: `503`.
- No se registra el código ni la respuesta cruda en logs.

Más adelante, IAM Authentico implementa la misma interfaz.

### Email del dueño

Dos caminos:

1. `AUTH_EMAIL` en `.env` (recomendado para producción). El bootstrap queda cerrado.
2. Bootstrap único si no hay `AUTH_EMAIL` ni dueño guardado: `POST /auth/setup` con
   email y `AUTH_SETUP_TOKEN`. Al guardar el dueño, el bootstrap responde `409` para
   siempre.

El email no se devuelve en las respuestas públicas; solo se indica si el setup está
pendiente.

### Sesión

Tabla `auth_session`:

- `id`.
- `token_hash` único (SHA-256 del token).
- `created_at`, `last_seen_at`, `expires_at`.
- `revoked_at`.
- `user_agent`, `ip_hash` opcionales.

El token es aleatorio (`secrets.token_urlsafe(32)`), se envía en cookie y solo se
guarda su hash.

Cookie:

- Nombre `mamayo_session`.
- `HttpOnly`.
- `SameSite=Lax`.
- `Secure` cuando `AUTH_COOKIE_SECURE=true` o la URL base es HTTPS.
- `Max-Age=30 días`.
- `Path=/`.

El cliente `openapi-fetch` usa `credentials: "include"`. CORS mantiene
`allow_credentials=True` y un origen explícito, nunca `*`.

### Rutas y protección

Públicas:

```text
GET  /health
GET  /auth/status
POST /auth/setup
POST /auth/request-code
POST /auth/verify
GET  /auth/session
POST /auth/logout
```

Protegidas: todas las demás, incluyendo actividades, dashboard, salud, planes,
competencias, IA, notas y sincronización manual.

La protección se aplica al incluir los routers con una dependencia `require_auth`. La
dependencia lee la cookie, valida el hash, comprueba vencimiento y revocación, y
actualiza `last_seen_at` como máximo una vez por hora.

### Flujo

1. `GET /auth/status` indica si hay dueño y si hay sesión.
2. Si no hay dueño, `/login` pide email y `AUTH_SETUP_TOKEN`; `POST /auth/setup`
   guarda el email y envía el OTP.
3. Si hay dueño, `POST /auth/request-code` envía el OTP a `AUTH_EMAIL` o al email
   guardado.
4. `POST /auth/verify` valida el código, crea la sesión y envía la cookie.
5. La PWA consulta `/auth/session` y navega a la ruta pedida.
6. `POST /auth/logout` revoca la sesión y borra la cookie.

### Rate limiting

Tabla `auth_throttle` con clave por acción/email/IP, ventana y contador.

- Solicitudes de código: máximo 3 por 10 minutos.
- Validaciones: máximo 5 por 10 minutos.
- Al superar: `429`.
- Persistente entre reinicios.

### UI

Nueva ruta `/login`:

- Paso de bootstrap si hace falta.
- Paso de enviar código.
- Paso de ingresar código.
- Mensajes de carga, error, éxito y sin conexión.

El layout raíz verifica la sesión al iniciar. Si falta, redirige a
`/login?next=<ruta>`. El dashboard agrega una acción **Salir**; el perfil completo
llega en otro cambio.

### Variables

| Variable | Uso |
|---|---|
| `AUTH_EMAIL` | Email del dueño; si existe, desactiva bootstrap |
| `AUTH_SETUP_TOKEN` | Token del bootstrap cuando no hay `AUTH_EMAIL` |
| `AUTH_SESSION_DAYS` | Duración de sesión, por defecto 30 |
| `AUTH_COOKIE_SECURE` | Forzar cookie Secure |
| `NOPASSME_API_KEY` | Clave de NoPass |
| `NOPASSME_API_URL` | Default `https://api.nopass.me/v1` |

### Seguridad

- No se registran OTP ni tokens.
- Token de sesión hasheado en base.
- Cookie HttpOnly y SameSite.
- CORS con credenciales y origen explícito.
- Rate limiting persistente.
- Bootstrap con token y cierre permanente.
- Sin multiusuario.

## Risks / Trade-offs

- **Dependencia de NoPass** → el login falla con `503` si el servicio no está
  disponible; la sesión existente sigue funcionando.
- **Email mal configurado** → el bootstrap permite corregirlo una vez; después requiere
  acceso al email.
- **Cookie en subdominios** → `app.` y `api.` comparten sitio; la cookie se emite para
  el host de la API y el cliente usa credenciales.
- **Rate limit en base** → una escritura extra por intento; aceptable para un usuario.
- **Sin recuperación avanzada** → si se pierde el email, se cambia `AUTH_EMAIL` o se
  reinicia el bootstrap en la base; documentar.
- **IAM futuro** → la sesión local se mantiene; IAM solo cambia la verificación de
  identidad.

## Migration Plan

1. Crear `auth_config`, `auth_session` y `auth_throttle`.
2. Configurar `AUTH_EMAIL` o `AUTH_SETUP_TOKEN`, `NOPASSME_API_KEY`.
3. Desplegar API y PWA con login.
4. Verificar request-code, validate, cookie, logout y 401.
5. Rollback: desactivar la dependencia de auth y eliminar las tablas nuevas.

## Open Questions

Ninguna bloqueante. IAM Authentico queda para un cambio posterior cuando exista el SDK
de Python.
