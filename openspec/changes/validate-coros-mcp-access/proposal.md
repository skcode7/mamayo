# Proposal

## Why

La integración con COROS es el mayor riesgo técnico del proyecto: no hay SDK propio y el acceso depende de OAuth y de las herramientas que exponga su servidor MCP. Antes de diseñar la sincronización, la base de datos o el adaptador `SportsDataSource`, hay que confirmar que una aplicación propia puede autenticarse, renovar la sesión y leer los datos necesarios. Validar esto primero evita construir el Hito 1 sobre capacidades supuestas.

## What Changes

- Incorporar una sonda CLI independiente en `tools/coros-mcp-probe/` para ejecutar el flujo completo contra el MCP de COROS.
- Implementar descubrimiento OAuth, detección de la vía de registro (CIMD, DCR o pre-registro), login con PKCE `S256` y callback local.
- Persistir tokens localmente con permisos restringidos, probar la renovación y detectar si el `refresh_token` rota.
- Listar las herramientas disponibles, guardar sus esquemas y ejecutar llamadas de lectura representativas.
- Registrar el resultado en una plantilla con la decisión habilitada: continuar con el adaptador, pedir pre-registro, diseñar reconexión o ajustar el alcance del Hito 1.
- No se implementa todavía la integración de producción, el esquema de base de datos ni la sincronización.

## Capabilities

### New Capabilities

- `integrations/coros-mcp`: autenticación OAuth, sesión MCP, renovación de tokens y descubrimiento de las capacidades reales de COROS.

### Modified Capabilities

Ninguna.

## Impact

- Código nuevo y aislado en `tools/coros-mcp-probe/`; no se despliega ni forma parte de `apps/`.
- Dependencias de la sonda: `mcp<2` y `httpx`; se gestionan con `uv` en su propio proyecto.
- No hay cambios en `apps/api`, `apps/web`, PostgreSQL ni el contrato OpenAPI.
- Dependencia externa crítica: OAuth y MCP de COROS, cuya disponibilidad y alcance condicionan el Hito 1.
- Los artefactos de la sonda (`out/`, `.mcp_oauth.json`) contienen datos personales y tokens; quedan fuera de Git.
