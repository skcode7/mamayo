# Proposal

## Why

La sincronización manual usa 7 días fijos. En producción la primera carga necesita
traer 20 días de actividades y salud, y después las sincronizaciones manuales deben ser
más livianas. Hoy el onboarding no permite elegir ese alcance ni dispara la primera
sincronización, así que el usuario llega al dashboard con datos incompletos.

## What Changes

- `POST /sync/manual` SHALL aceptar `days` (1–90) con default **5**.
- `days` SHALL aplicar el lookback de actividades y salud; planes/calendario SHALL
  mantener el rango actual de hoy a +14 días.
- El onboarding SHALL pedir los días de la primera sincronización, con default **20**.
- Al confirmar el onboarding, la PWA SHALL guardar el perfil y luego ejecutar la
  sincronización total con los días elegidos, mostrando progreso.
- Si la primera sincronización falla, el perfil SHALL quedar completo y la PWA SHALL
  permitir reintentar desde el dashboard.
- El cliente web SHALL permitir `syncAll(days)` y la sincronización manual del menú
  SHALL usar 5 días.
- Los defaults SHALL quedar aislados en constantes documentadas para poder moverlos a
  una tabla de parámetros en un cambio posterior.
- No se agrega tabla de configuración ni se persisten los días en esta iteración.

## Capabilities

### New Capabilities

- Ninguna.

### Modified Capabilities

- `manual-sync`: parámetro `days` con default 5 y alcance de la primera carga.
- `web-profile`: días de sincronización inicial en onboarding y primera sync tras
  confirmar.

## Impact

- `apps/api/app/manual_sync/` (router, service, schemas si aplica) y tests.
- `apps/api/app/sports/router.py` y `apps/api/app/health/router.py` solo si se ajustan
  defaults; el cambio principal es en la sync manual.
- `apps/web/src/lib/api/client.ts` (`syncAll(days)`).
- `apps/web/src/routes/onboarding/+page.svelte`.
- `docs/manual-sync.md` si existe, `docs/profile.md` y READMEs.
- Sin migración de base de datos.
- La primera sincronización de 20 días puede tardar más que una manual; la UI debe
  mostrar progreso y no perder el perfil si falla.
