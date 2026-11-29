# Tasks

## 1. Scaffold de la sonda

- [x] 1.1 Crear `tools/coros-mcp-probe/` con `uv init`, Python 3.13+ y las dependencias `mcp<2`, `httpx` y `pytest` (dev); verificar con `uv sync` y `uv run python --version`.
- [x] 1.2 Agregar `tools/coros-mcp-probe/README.md` con variables de entorno, comandos y advertencia sobre tokens; verificar que cada comando documentado exista en `--help`.
- [x] 1.3 Confirmar que `out/` y `.mcp_oauth.json` quedan ignorados en cualquier nivel del repo con `git check-ignore -v tools/coros-mcp-probe/out tools/coros-mcp-probe/.mcp_oauth.json`.

## 2. Descubrimiento OAuth

- [x] 2.1 Implementar `discover` a partir del script de la guía: `initialize` sin autenticar, expectativa de `401`, lectura de `WWW-Authenticate` y resolución de metadatos RFC 9728/RFC 8414; verificar con tests de armado de URLs y parseo usando `httpx.MockTransport`.
- [x] 2.2 Reportar la vía de registro disponible (CIMD, DCR o pre-registro) y fallar con mensaje accionable cuando no haya ninguna; verificar con tests para los tres casos.
- [x] 2.3 Guardar `out/discovery.json` y mostrar un resumen de endpoints, PKCE, grants y scopes; verificar el contenido del archivo en un test.

## 3. Autorización y sesión local

- [x] 3.1 Implementar el servidor de callback en `localhost` con validación de `state` y puerto configurable; verificar con tests de callback válido, error y `state` incorrecto.
- [x] 3.2 Integrar `OAuthClientProvider` con PKCE `S256` y persistencia en `.mcp_oauth.json`; verificar que el archivo se cree con permisos `0600` en un test.
- [x] 3.3 Redactar tokens y credenciales de toda salida de consola y logs; verificar con un test que ninguna salida contenga `access_token` ni `refresh_token`.
- [x] 3.4 Implementar `reset` para borrar la sesión local sin tocar `out/`; verificar con un test que el archivo desaparece y los resultados permanecen.
- [x] 3.5 Ejecutar el login real con una cuenta COROS y navegador; verificar que el callback completa, que una segunda ejecución no pide login y que `.mcp_oauth.json` tiene permisos `0600`.

## 4. Renovación de tokens

- [x] 4.1 Implementar `refresh` contra el `token_endpoint`, manejando `expires_in` y rotación del `refresh_token`; verificar con tests de respuesta exitosa, rotación y error.
- [x] 4.2 Reportar el caso sin `refresh_token` como "requiere reconexión" y no intentar renovar; verificar con un test de sesión sin token.
- [x] 4.3 Ejecutar `refresh` contra el servidor real y registrar código HTTP, `expires_in` y si hubo rotación; verificar que el nuevo token quede guardado y que no se imprima su valor.

## 5. Inventario y llamadas de validación

- [x] 5.1 Implementar `tools` para listar herramientas y guardar esquemas completos en `out/tools.json`; verificar con un test de serialización y con el listado real.
- [x] 5.2 Implementar `call <herramienta> [json|@archivo]` y guardar la respuesta cruda en `out/raw_<herramienta>.json`; verificar con tests de parseo de argumentos y de respuesta con `isError`.
- [x] 5.3 Ejecutar llamadas reales a actividades, métricas diarias/históricas, FIT o series y escritura, cuando existan; verificar contra la app de COROS una ventana de 7 días y registrar qué herramientas faltan.
- [x] 5.4 Documentar si las respuestas son JSON estructurado o texto libre y el trabajo de parseo estimado; verificar que la conclusión quede en el registro de validación.

## 6. Registro y decisión

- [x] 6.1 Crear `docs/coros-mcp-validation.md` con el checklist de las fases A-E, fecha, región/URL, versión de `mcp` y tabla de decisión; verificar que no incluya tokens ni datos de entrenamiento.
- [x] 6.2 Completar el registro con los resultados reales y la decisión (continuar, pre-registro, reconexión o ajustar Hito 1); verificar que cada fase tenga un resultado explícito.
- [x] 6.3 Actualizar la sección de COROS del `README.md` con el resultado y un enlace al registro; verificar que los enlaces relativos resuelvan.
- [x] 6.4 Revisar que `git status --ignored` no incluya tokens ni respuestas crudas en el índice y que `docs/coros-mcp-validation.md` no contenga secretos.

## 7. Verificación final

- [x] 7.1 Ejecutar `uv run pytest` en `tools/coros-mcp-probe/` y verificar que toda la suite pasa.
- [x] 7.2 Ejecutar la secuencia `discover`, `tools`, `refresh`, `call` y `reset` en ese orden; verificar que cada comando termina con el código esperado y que `reset` deja la sesión limpia.
- [x] 7.3 Ejecutar `openspec validate validate-coros-mcp-access --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar el cambio una vez revisados los resultados y la decisión.
- Si la validación falla, registrar el bloqueo y ajustar el alcance del Hito 1 antes de archivar.
