# Design

## Context

La API ya completa OAuth, cifra tokens en PostgreSQL y renueva con rotación. La sonda validó que `querySportRecords` devuelve un resumen de texto y que las actividades incluyen `labelId`, `sportType`, timestamps y métricas variables. También confirmó que `queryActivityFitFileDownloadUrls` devuelve una URL firmada de `s3.coros.com` y que la cuota es de 50 archivos por usuario cada 24 horas. Ver `proposal.md` y las delta specs para el contrato.

## Goals / Non-Goals

**Goals:**

- Importar actividades de un rango de días bajo demanda.
- Normalizar el texto de COROS a un modelo propio y estable.
- Descargar los FIT y conservarlos en S3 con metadatos e integridad.
- Evitar duplicados y conservar la respuesta original.
- Exponer un historial consultable y una URL temporal para el FIT.

**Non-Goals:**

- Sincronizar salud, sueño, HRV, planes o entrenamientos.
- Importar series detalladas o analizar el contenido del FIT.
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

### FIT desde URL firmada hacia S3

Para cada actividad, la API llama `queryActivityFitFileDownloadUrls` y descarga el archivo con httpx; luego lo sube a S3 con `boto3`. Se descarta `downloadActivityFitFiles` porque devuelve binario embebido en la respuesta MCP, complica el payload y aumenta la memoria. La URL firmada no se persiste: se usa y se descarta.

La clave S3 es estable: `coros/fit/{sport_type}/{external_id}.fit`. `activity_files` guarda `activity_id`, `s3_key`, `size_bytes`, `sha256`, `content_type` y `downloaded_at`. La descarga es idempotente: si el registro existe y `head_object` confirma el objeto, se omite; si falta, se vuelve a descargar.

### Cuota y errores de FIT

COROS limita a 50 archivos por usuario cada 24 horas. La API consulta una URL por actividad y procesa como máximo 50 por sincronización, registrando `files_downloaded`, `files_skipped`, `files_failed` y una advertencia si se agota la cuota. Un fallo de FIT no revierte actividades ni marca la sincronización completa como fallida.

### Payload crudo y auditoría

`coros_raw_payload` guarda el resultado completo de `querySportRecords` como JSON, con herramienta y fecha. `sync_runs` registra `scope`, inicio, fin, estado, días, actividades encontradas/creadas/actualizadas/omitidas y conteos de FIT. Las actividades apuntan al payload que las originó. Los payloads y los FIT son datos personales: no se exponen en la API.

### Endpoints

- `POST /integrations/coros/sync?days=7`: valida el rango, exige conexión, importa actividades y procesa FIT.
- `GET /activities?limit=50&offset=0&from=YYYY-MM-DD&to=YYYY-MM-DD&sport_type=100`: historial paginado.
- `GET /activities/{id}/fit`: URL firmada de corta duración o `404`.
- Los errores de COROS no incluyen tokens; el listado no incluye payloads ni claves S3.

### Configuración S3

Variables: `S3_ENDPOINT`, `S3_BUCKET`, `S3_ACCESS_KEY`, `S3_SECRET_KEY`, `S3_REGION`. Local usa MinIO; producción usa Backblaze. Si faltan, la sincronización de actividades continúa y el FIT queda deshabilitado con una advertencia. La API verifica el bucket al arrancar; en local puede crearlo si no existe.

## Risks / Trade-offs

- **El formato de texto de COROS cambia** → parser con fixtures sintéticos y tests de campos ausentes; conservar el payload crudo para reprocesar.
- **Sincronización lenta o MCP caído** → endpoint manual, timeout y sync run fallida; no bloquear la API.
- **Cuota de 50 FIT por 24 h** → procesar en lotes, registrar advertencia y permitir reintentar al día siguiente.
- **URL firmada vencida o descarga interrumpida** → descargar inmediatamente y registrar el fallo sin marcar archivo completo.
- **Costo/credenciales de S3** → configuración por entorno, bucket separado y claves con permisos mínimos.
- **Duplicados por identifiers reutilizados** → clave `(external_id, sport_type)` y pruebas de doble sync.
- **Datos personales en payloads y FIT** → no exponerlos y restringir el acceso a la base y al bucket.

## Migration Plan

1. Crear las tablas `activities`, `activity_files`, `coros_raw_payload` y `sync_runs` con Alembic.
2. Configurar MinIO local y el bucket; en producción, Backblaze y sus credenciales.
3. Desplegar la API y ejecutar `alembic upgrade head`.
4. Probar una sincronización de 7 días, verificar actividades y archivos, y repetir para comprobar idempotencia.
5. Rollback: eliminar las tablas nuevas; los objetos S3 quedan huérfanos y se pueden borrar aparte.

## Open Questions

- Mapeo de nombres de disciplina: usar el texto devuelto por COROS (`Outdoor Run`, `Strength`) como nombre visible y el código como clave.
- Análisis del contenido FIT: cambio posterior; esta capa solo conserva el archivo.
