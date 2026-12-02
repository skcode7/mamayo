# Autenticación OTP

La app usa un OTP de un solo uso enviado por NoPass.me para un único dueño. No hay
multiusuario ni contraseñas.

## Flujo

1. `GET /auth/status` indica si falta configurar el dueño y si hay sesión.
2. Si no hay dueño:
   - `/login` muestra email y `AUTH_SETUP_TOKEN`.
   - `POST /auth/setup` guarda el email y envía el OTP.
3. Si ya hay dueño:
   - `POST /auth/request-code` envía el OTP al email configurado.
4. `POST /auth/verify` valida el código y crea la sesión.
5. La cookie `mamayo_session` dura 30 días.
6. `POST /auth/logout` revoca la sesión.

NoPass maneja el código, su envío y su expiración. La API no guarda el OTP.

## Variables

| Variable | Uso |
|---|---|
| `AUTH_EMAIL` | Email del dueño. Si existe, desactiva el bootstrap |
| `AUTH_SETUP_TOKEN` | Token del bootstrap cuando no hay `AUTH_EMAIL` |
| `AUTH_SESSION_DAYS` | Duración de sesión, por defecto 30 |
| `AUTH_COOKIE_SECURE` | Forzar cookie Secure; en producción debe ser `true` |
| `NOPASSME_API_KEY` | Clave de NoPass |
| `NOPASSME_API_URL` | Default `https://api.nopass.me/v1` |

En producción se recomienda `AUTH_EMAIL` en `.env` y `AUTH_COOKIE_SECURE=true`.
En local se puede usar `AUTH_SETUP_TOKEN` y hacer el bootstrap desde `/login`.

## NoPass

```http
POST https://api.nopass.me/v1/verify/init
X-Api-Key: NOPASSME_API_KEY
Content-Type: application/json
```

```json
{
  "target": "owner@example.com",
  "target_type": "email",
  "subject": "Código de acceso a Mamayo",
  "content": "<p>Tu código es <b>%code%</b>.</p>",
  "expires_in": 600
}
```

```http
POST https://api.nopass.me/v1/verify/validate
Content-Type: application/json
```

```json
{
  "target": "owner@example.com",
  "target_type": "email",
  "code": 123456
}
```

El adaptador está en `apps/api/app/auth/nopass.py`. IAM Authentico podrá implementar
la misma interfaz `OtpProvider` más adelante.

## Sesión y cookie

- Token aleatorio de 32 bytes; en la base solo se guarda su SHA-256.
- Cookie `mamayo_session`, `HttpOnly`, `SameSite=Lax`, `Path=/`.
- `Secure` cuando `AUTH_COOKIE_SECURE=true` o `APP_BASE_URL` usa HTTPS.
- 30 días por defecto.
- Logout marca `revoked_at`; una cookie revocada recibe `401`.

## Rutas

Públicas:

```http
GET  /health
GET  /auth/status
POST /auth/setup
POST /auth/request-code
POST /auth/verify
GET  /auth/session
POST /auth/logout
```

El resto requiere sesión. El callback de COROS se mantiene público porque viene de
una redirección externa y se protege con `state` OAuth.

## Rate limiting

- 3 solicitudes de código por 10 minutos por email/IP.
- 5 validaciones por 10 minutos por email/IP.
- Al superar: `429`.
- El contador se guarda en `auth_throttle`, no en memoria.

## Pruebas

Los tests usan un proveedor falso. Para probar un login real:

1. Definir `AUTH_EMAIL` o usar el bootstrap con `AUTH_SETUP_TOKEN`.
2. Abrir `/login`.
3. Pedir el código y revisar el email.
4. Ingresar el código.
5. Verificar que la cookie dura 30 días y que `/auth/logout` la revoca.

No se deben registrar códigos ni tokens en logs.
