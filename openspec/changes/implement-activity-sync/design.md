# Design

## Context

La API ya completa OAuth, cifra tokens en PostgreSQL y renueva con rotación. La sonda validó que `querySportRecords` devuelve un resumen de texto y que las actividades incluyen `labelId`, `sportType`, timestamps y métricas variables según la disciplina. Ver `proposal.md` para la motivación y las delta specs para el contrato.

## Goals / Non-Goals

**Goals:**

- Importar actividades de un rango de días bajo demanda.
- Normalizar el texto de COROS a un modelo propio y estable.
- Evitar duplicados y conservar la respuesta original.
- Exponer un historial consultable para el futuro dashboard.

**Non-Goals:**

- Sincronizar salud, sueño, HRV, planes o entrenamientos.
- Importar archivos FIT o series detalladas.
- Crear UI, gráficos o sincronización automática.
- Escribir datos en COROS.

## Decisions

### Cliente MCP asíncrono y desacoplado

`CorosMCPDataSource` implementa `SportsDataSource` y usa el SDK `mcp<2` con `streamable_http_client` y un `httpx.AsyncClient` que envía `Authorization: Bearer <token>`.
El token se obtiene con `CorosTokenManager` antes de abrir la sesión MCP. La interfaz permite sustituir COROS por importación FIT o datos manuales sin tocar la capa de sincronización. Alternativa descartada: llamar al MCP desde el router, que mezcla transporte, parseo y persistencia.

### Parseo por bloques con campos opcionales

El resumen de `querySportRecords` es texto, no JSON. El parser separa bloques por actividad, lee fecha, disciplina, duración, distancia, ritmo, FC, calorías, series, ubicación, timestamps y `labelId`/`sportType`. Cada campo es opcional salvo identificador, deporte y fecha; un bloque inválido se omite y se cuenta. Alternativa descartada: expresiones regulares sobre todo el texto, que fallan con campos ausentes o disciplinas distintas.

### Unidades canónicas

La base guarda duración en segundos, distancia en metros y ritmo en segundos por kilómetro. El parser convierte `1:28:16`, `13.50 km` y `6:32 /km`. La API puede formatear luego para la PWA. Esto evita ambigüedad y facilita cálculos.

### Persistencia con clave externa

`activities` tiene una restricción única `(external_id, sport_type)`. El repositorio busca, actualiza o inserta; una segunda sincronización actualiza sin duplicar. Se usa lógica portable (select + insert/update) en lugar de `ON CONFLICT` específico de PostgreSQL, porque los tests corren con SQLite. La concurrencia es baja: una sola conexión y sincronización manual.

### Payload crudo y auditoría

`coros_raw_payload` guarda el resultado completo de la herramienta como JSON, con herramienta y fecha. `sync_runs` registra inicio, fin, estado, días, encontrados, creados, actualizados, omitidos y error. Las actividades apuntan al payload que las originó. Los payloads son datos personales: no se exponen en la API.

### Endpoint de sincronización

`POST /integrations/coros/sync?days=7` valida el rango, exige conexión, renueva el token si hace falta, llama al MCP, parsea, persiste y devuelve un resumen. Si COROS no está conectado responde `409`; si el MCP falla, `502` y la ejecución queda fallida. No hay job en background en esta etapa.

### Consulta de historial

`GET /activities?limit=50&offset=0&from=YYYY-MM-DD&to=YYYY-MM-DD&sport_type=100` devuelve actividades ordenadas por inicio descendente, con total y página. No incluye payloads crudos ni tokens.

## Risks / Trade-offs

- **El formato de texto de COROS cambia** → parser con fixtures sintéticos y tests de campos ausentes; conservar el payload crudo para reprocesar.
- **Sincronización lenta o MCP caído** → endpoint manual, timeout y sync run fallida; no bloquear la API.
- **Token expira durante la llamada** → renovar antes de abrir la sesión y reintentar una vez si el MCP responde `401`.
- **Duplicados por identifiers reutilizados** → clave `(external_id, sport_type)` y pruebas de doble sync.
- **Datos personales en payloads** → no exponerlos y restringir el acceso a la base.
- **SQLite vs PostgreSQL** → repositorio portable; migración y smoke test contra PostgreSQL.

## Migration Plan

1. Crear las tablas `activities`, `coros_raw_payload` y `sync_runs` con Alembic.
2. Desplegar la API y ejecutar `alembic upgrade head`.
3. Probar una sincronización de 7 días y verificar el listado.
4. Rollback: eliminar las tablas nuevas; no afecta OAuth.

## Open Questions

- Mapeo de nombres de disciplina: usar el texto devuelto por COROS (`Outdoor Run`, `Strength`) como nombre visible y el código como clave.
- Sincronización de salud y métricas diarias: cambio posterior.
