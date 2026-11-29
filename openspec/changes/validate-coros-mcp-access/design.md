# Design

## Context

Ver `proposal.md` para la motivación. El repositorio todavía no tiene scaffold de `apps/api` ni `apps/web`; la única base ejecutable es la guía local `info/guia_prueba_mcp_coros_python.md`, que ya contiene un script de sonda y fija `mcp<2` porque la API 1.x del SDK es distinta de la 2.x. La validación debe ser reproducible sin introducir dependencias en la aplicación.

## Goals / Non-Goals

**Goals:**

- Ejecutar el flujo OAuth completo contra el MCP de COROS y determinar la vía de registro disponible.
- Confirmar si hay `refresh_token`, si rota y si la renovación funciona.
- Inventariar las herramientas reales y validar lectura de actividades, métricas, FIT/series y escritura cuando existan.
- Producir un registro verificable con la decisión que habilita o bloquea el Hito 1.

**Non-Goals:**

- Implementar el adaptador `SportsDataSource` de producción.
- Crear tablas, migraciones o almacenamiento cifrado de tokens en PostgreSQL.
- Sincronizar actividades o construir UI.
- Automatizar el login en CI: requiere navegador y una cuenta real.

## Decisions

### Sonda aislada en `tools/coros-mcp-probe/`

Se crea un proyecto Python independiente con `uv`, `mcp<2` y `httpx`, fuera de `apps/`. Así la validación no condiciona el stack de la aplicación y puede eliminarse sin afectar el producto. Alternativa descartada: agregar la sonda a `apps/api`, que obligaría a montar el scaffold antes de validar el riesgo principal.

### SDK de MCP 1.x, pineado

Se usa `mcp<2` y la API `ClientSession` + `streamable_http_client` documentada en la guía. La serie 2.x cambia el cliente y el callback de autorización; migrar ahora agrega riesgo sin beneficio para una prueba. La versión queda registrada en el resultado. Alternativa descartada: usar solo MCP Inspector, que no produce un flujo repetible ni deja resultados estructurados.

### Callback local y PKCE

El login abre el navegador y escucha `http://localhost:3030/callback` por defecto. Se valida `state` y se usa PKCE `S256`. El puerto es configurable con `CALLBACK_PORT` para evitar conflictos. En producción el callback será una URL HTTPS de la API; esa diferencia se documenta y se resuelve en el cambio de integración.

### Persistencia local de sesión

Los tokens y la información del cliente se guardan en `.mcp_oauth.json` con permisos `0600`. No se usa base de datos ni cifrado en esta etapa. El archivo está ignorado por Git y el comando `reset` lo elimina. Alternativa descartada: guardar tokens en variables de entorno, que complica la rotación y la reanudación del flujo.

### Salidas crudas y registro sanitizado

La sonda escribe `out/discovery.json`, `out/tools.json` y `out/raw_<herramienta>.json` con las respuestas completas. `out/` está ignorado por Git porque contiene datos personales. El registro versionado se escribe en `docs/coros-mcp-validation.md` con el checklist y la decisión, sin tokens ni datos de entrenamiento.

### CLI con comandos explícitos

Comandos: `discover`, `tools`, `call <herramienta> [json|@archivo]`, `refresh` y `reset`. Cada comando falla con código distinto de cero ante errores y muestra un mensaje accionable. La salida nunca imprime tokens. Alternativa descartada: un único comando que hace todo, que impide aislar en qué fase falla el flujo.

### Pruebas proporcionales al riesgo

Se agregan tests unitarios para el parseo de metadatos, la validación de `state`, la redacción de secretos y los permisos del archivo de sesión. El flujo OAuth real se prueba manualmente con una cuenta COROS y queda documentado en el checklist; no se mockea el servidor externo como prueba de aceptación.

## Risks / Trade-offs

- **Registro restringido o `redirect_uri` no permitido** → probar CIMD/DCR, usar Inspector y, si persiste, solicitar pre-registro a COROS.
- **Sin `refresh_token`** → aceptar reautenticación periódica y diseñar el flujo "Reconectar COROS" en el Hito 1.
- **Respuestas en texto libre** → conservar siempre la respuesta cruda y presupuestar parseo en el adaptador.
- **URL regional incorrecta** → `COROS_MCP_URL` obligatoria y error explícito en `discover`.
- **Fuga de tokens en logs o commits** → redacción, permisos `0600`, `.gitignore` y revisión del resultado antes de commitear.
- **Cambios de esquema de herramientas** → el inventario crudo permite reprocesar sin repetir el login.
- **Diferencia de versión de Python** → la sonda corre con Python 3.13+; la aplicación usará 3.15+. No se comparte entorno virtual.

## Migration Plan

No hay migración de producción. Si la validación falla, se elimina `tools/coros-mcp-probe/` y se registra la decisión en `docs/coros-mcp-validation.md`. Si funciona, el siguiente cambio implementa el adaptador usando los esquemas capturados.

## Open Questions

- URL exacta del callback HTTPS de producción y mecanismo de almacenamiento cifrado de tokens: se resuelven en el cambio de integración, no afectan esta validación.
- Proveedor de transcripción: independiente del acceso a COROS.
