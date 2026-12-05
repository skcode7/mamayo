# Proposal

## Why

Las reglas actuales piden verificar comandos y respetar seguridad, pero no dan a los agentes una secuencia concreta para desplegar Mamayo con Coolify CLI. Un runbook breve en `AGENTS.md` evitará desplegar una rama equivocada, exponer secretos o dejar recursos temporales junto a `mamayo-app`.

## What Changes

- Agregar a `AGENTS.md` un procedimiento operativo para publicar y desplegar `main` mediante Coolify CLI.
- Incluir la verificación del contexto, recursos y dominios de Mamayo, despliegue de API y web, migraciones y smoke tests.
- Indicar que la base de datos debe permanecer privada, los secretos no se imprimen ni se comparten, no se modifican proyectos ajenos y el recurso web final se llama `mamayo-app`.
- Enlazar `docs/production.md` para configuración detallada y recuperación, evitando duplicar sus instrucciones.

## Capabilities

### New Capabilities

- Ninguna. Es documentación operativa para agentes; `.openspec.yaml` declara `skip_specs: true`.

### Modified Capabilities

- Ninguna.

## Impact

- `AGENTS.md`.
- Referencia a `docs/production.md`; no se modificarán aplicaciones, configuración de Coolify ni otros proyectos.
