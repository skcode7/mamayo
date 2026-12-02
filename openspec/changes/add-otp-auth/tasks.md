# Tasks

## 1. Modelo y proveedor

- [ ] 1.1 Crear `auth_config`, `auth_session` y `auth_throttle` con migración; verificar upgrade/downgrade.
- [ ] 1.2 Implementar `OtpProvider` y `NopassOtpProvider` con `verify/init` y `verify/validate`; verificar éxito, código inválido, error de red y que no se registre el código.
- [ ] 1.3 Agregar configuración `AUTH_EMAIL`, `AUTH_SETUP_TOKEN`, `AUTH_SESSION_DAYS`, `AUTH_COOKIE_SECURE`, `NOPASSME_API_KEY` y `NOPASSME_API_URL`; verificar `.env.example`.

## 2. Servicio y API

- [ ] 2.1 Implementar el servicio de auth con setup, request, verify, session y logout, sesión de 30 días y token hasheado; verificar creación, expiración y revocación.
- [ ] 2.2 Implementar rate limiting persistente para solicitudes y validaciones; verificar `429` y que no se llame a NoPass al superar el límite.
- [ ] 2.3 Exponer `/auth/status`, `/auth/setup`, `/auth/request-code`, `/auth/verify`, `/auth/session` y `/auth/logout`; verificar bootstrap, código válido/inválido y cookie.
- [ ] 2.4 Proteger los routers de datos con `require_auth`, mantener públicas las rutas de auth y `/health`, y configurar CORS con credenciales; verificar `401` sin sesión y `200` con sesión.

## 3. PWA

- [ ] 3.1 Configurar el cliente API con `credentials: include` y manejo de `401`; verificar que las llamadas lleven la cookie.
- [ ] 3.2 Crear `/login` con bootstrap, envío de código y validación; verificar carga, error, éxito y sin conexión.
- [ ] 3.3 Implementar el control de sesión en el layout y la redirección con ruta de retorno; verificar sesión válida, ausencia y expiración.
- [ ] 3.4 Agregar logout en el dashboard y verificar que vuelva a `/login`.
- [ ] 3.5 Revisar `/login` en 360 px y escritorio: foco, teclado, sin desbordes y mensajes claros.

## 4. Documentación y verificación

- [ ] 4.1 Crear `docs/auth.md` y actualizar `docs/web.md`, README y `.env.example`; verificar que no se expongan secretos.
- [ ] 4.2 Agregar tests de proveedor, servicio, rate limit, sesión, protección y bootstrap; verificar los casos.
- [ ] 4.3 Ejecutar `uv run pytest` en `apps/api/` y verificar toda la suite.
- [ ] 4.4 Ejecutar `pnpm check`, `pnpm build` y la verificación de PWA; revisar login en 360 px y escritorio.
- [ ] 4.5 Ejecutar `openspec validate add-otp-auth --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Implementar y archivar `add-otp-auth` después de probar un login real con el email configurado.
- Mantener la interfaz de proveedor para IAM Authentico cuando exista el SDK de Python.
- Perfil y onboarding de datos se planifican en `add-profile-onboarding`.
