# coros-mcp-probe

Sonda aislada para validar el acceso OAuth y las herramientas del MCP de COROS.
No forma parte de `apps/` ni se despliega.

## Requisitos

- Python 3.13+.
- [`uv`](https://docs.astral.sh/uv/).
- Navegador en la misma máquina (el callback llega a `localhost`).
- Cuenta COROS activa.

## Instalación

```bash
cd tools/coros-mcp-probe
uv sync
```

## Variables de entorno

| Variable | Requerida | Uso |
|---|---|---|
| `COROS_MCP_URL` | Sí | URL del MCP según la región de la cuenta |
| `CALLBACK_PORT` | No | Puerto del callback local (por defecto `3030`) |
| `COROS_SCOPE` | No | Scope a solicitar; usar uno de `scopes_supported` |
| `COROS_CLIENT_METADATA_URL` | No | URL HTTPS del documento CIMD, si se usa esa vía |

URLs por región:

| Región | URL |
|---|---|
| Global | `https://mcp.coros.com/mcp` |
| China continental | `https://mcpcn.coros.com/mcp` |
| Europa | `https://mcpeu.coros.com/mcp` |
| Estados Unidos | `https://mcpus.coros.com/mcp` |

```bash
export COROS_MCP_URL="https://mcp.coros.com/mcp"
```

## Comandos

```bash
uv run coros-mcp-probe discover
uv run coros-mcp-probe tools
uv run coros-mcp-probe call <herramienta> '{}'
uv run coros-mcp-probe call <herramienta> @args.json
uv run coros-mcp-probe refresh
uv run coros-mcp-probe reset
```

- `discover` no inicia sesión: verifica el `401`, resuelve metadatos OAuth y detecta CIMD, DCR o pre-registro.
- `tools` abre el navegador si hace falta, completa PKCE y lista las herramientas.
- `call` invoca una herramienta y guarda la respuesta cruda.
- `refresh` renueva el token y detecta si rota.
- `reset` borra únicamente la sesión local.

## Salidas

| Ruta | Contenido |
|---|---|
| `out/discovery.json` | Metadatos OAuth y vía de registro |
| `out/tools.json` | Esquemas completos de las herramientas |
| `out/raw_<herramienta>.json` | Respuesta cruda de cada llamada |
| `.mcp_oauth.json` | Tokens y datos del cliente OAuth |

`out/` y `.mcp_oauth.json` están ignorados por Git porque contienen datos
personales y secretos.

## Seguridad

- No imprimir ni copiar tokens en issues, logs o commits.
- `.mcp_oauth.json` se crea con permisos `0600`.
- Al terminar, ejecutar `reset` y, si corresponde, revocar el acceso desde COROS.
- Las respuestas crudas son datos de entrenamiento: no versionarlas.
