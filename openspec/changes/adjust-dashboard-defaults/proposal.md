# Proposal

## Why

El dashboard abre con 28 días, aunque el uso diario suele mirar la última semana. Las
tarjetas de actividades y competencias repiten “Las últimas tres, aunque estén fuera
del periodo”, un texto que ya explica el título y la propia lista.

## What Changes

- Cambiar el periodo predeterminado del dashboard de 28 a **7 días**.
- Quitar el subtítulo “Las últimas tres, aunque estén fuera del periodo” de las
  tarjetas de actividades y competencias.
- Mantener el selector de 7, 28 y 90 días.
- No cambiar la cantidad de elementos ni los enlaces “Ver todas”.

## Capabilities

### New Capabilities

Ninguna.

### Modified Capabilities

- `web-dashboard`: cambia el periodo predeterminado y elimina el subtítulo redundante
  de las listas recientes.

## Impact

- `apps/web/src/routes/+page.svelte`.
- `docs/web.md` y `apps/web/README.md`.
- Sin cambios de API, base de datos ni dependencias.
