# Design

## Context

Ver `proposal.md - Why`. La causa observada fue un `S3_ENDPOINT` sin esquema:
`boto3.client()` lanzó `ValueError` al construir la dependencia de `POST /sync/manual`
y `POST /integrations/coros/sync`, antes de ejecutar COROS. El frontend recibió un
`500` y mostró el texto genérico de sincronización.

Hoy `S3Storage` crea los clientes boto3 en el constructor, `SyncService` recibe esa
dependencia y los routers de sync no capturan errores de construcción. Los servicios
de actividades, salud y planes ya comparten `SyncError`, pero no tienen un código
estable ni mensajes unificados. `/sync/manual` ya aísla los ámbitos en un `try` por
scope, aunque una falla de dependencia ocurre antes de llegar a ese aislamiento.

## Goals / Non-Goals

**Goals:**

- Evitar que una configuración S3 inválida o un fallo de FIT aborte la sincronización.
- Normalizar endpoints S3 sin impedir el arranque de la API.
- Unificar códigos y mensajes seguros para los errores de sync.
- Presentar en la UI el ámbito, la causa y las advertencias reales.
- Cubrir el comportamiento con pruebas de regresión para el caso de producción.

**Non-Goals:**

- Agregar reintentos automáticos, backoff o un worker.
- Persistir códigos de error en una migración de base.
- Cambiar el contrato de datos deportivos o las reglas de negocio de COROS.
- Implementar un panel de estado S3 o de configuración desde la UI.

## Decisions

### 1. Normalizar S3 en `Settings` y degradar en `S3Storage`

`Settings` normaliza `S3_ENDPOINT` y `S3_PUBLIC_ENDPOINT`: recorta espacios, antepone
`https://` cuando falta el esquema y quita la barra final. La validación de host no
detiene el arranque porque S3 es opcional para el resto de la API.

`S3Storage` deja de propagar excepciones del constructor. Intenta crear los clientes y,
si falla, registra el detalle técnico en el log del servidor, deja `enabled=False` y
expone un motivo seguro (`S3 no configurado` o `Configuración S3 inválida; revisa
S3_ENDPOINT y S3_REGION`). Las operaciones siguen lanzando `S3NotConfigured` con ese
motivo, y el router de FIT lo traduce a `503`.

Alternativas:

- Fallar al arrancar si el endpoint es inválido: descartado porque una variable
  opcional no debe tumbar la API ni impedir la sincronización de COROS.
- Crear el cliente de forma perezosa en la primera operación: descartado porque el
  error seguiría apareciendo dentro del sync y complicaría el reporte de advertencias.

### 2. Códigos y mensajes en una clasificación compartida

`SyncError` incorpora `code` además de `status_code`. Se agrega una función compartida
que clasifica excepciones de sync:

| Causa | HTTP | Código | Mensaje |
|---|---|---|---|
| COROS sin conexión | 409 | `coros_not_connected` | Volver a conectar COROS |
| MCP de COROS caído | 502 | `coros_unavailable` | Reintentar en unos minutos |
| Error inesperado | 500 | `sync_failed` | Mensaje genérico seguro |

Los servicios de actividades, salud y planes usan la misma clasificación. El detalle de
la excepción se registra en el servidor con `logger.exception`; la respuesta solo lleva
el mensaje seguro. Los routers mantienen `detail` como texto para no romper el cliente
actual y agregan el código en la cabecera `X-Error-Code`.

Alternativas:

- Devolver `detail` como objeto: útil a futuro, pero exige cambiar el cliente y el
  esquema generado; se evita en este cambio.
- Duplicar la tabla en cada servicio: descartado para no divergir mensajes.

### 3. Advertencias para degradación, errores para fallos

Un fallo de S3, bucket, FIT o cuota no es un fallo de sincronización: el ámbito termina
`completed`, incrementa los contadores de archivos omitidos o fallidos y agrega una
advertencia. `_sync_fits` usa el motivo de `S3Storage` para que la advertencia sea
accionable, sin incluir credenciales. Los fallos de COROS, MCP o errores inesperados
del ámbito sí marcan `failed`.

`ManualSyncService` captura `SyncError` para conservar su código y mensaje; cualquier
otra excepción se registra y se transforma en un mensaje seguro con código
`scope_failed`. El bucle sigue ejecutando todos los ámbitos y el estado global se
calcula como hoy: `completed`, `partial` o `failed`.

### 4. Contrato de `ManualScopeRead`

Se agrega `code: str | None` al resultado por ámbito. `error` conserva el mensaje
seguro. Es un campo opcional y compatible con clientes existentes. La web se regenera
desde OpenAPI; no se edita el `schema.d.ts` a mano.

### 5. Formateo de la UI centralizado

Se crea un helper en `apps/web/src/lib` que recibe `ManualSyncResult` o `SyncResult` y
devuelve texto y tono (`success`, `warning`, `error`). Reglas:

- `failed` o error de petición: tono `error`, mensaje de la API.
- `partial` o resultado con advertencias: tono `warning`, detalle del ámbito fallido y
  de lo omitido.
- Todo correcto: tono `success`.
- Nunca reemplazar el mensaje de la API por “No se pudo sincronizar con COROS” si la
  API ya explicó la causa.

El dashboard, `/activities` y `SyncButton` usan el helper. `/onboarding` puede seguir
usando el mensaje de la API sin cambiar su flujo actual.

## Risks / Trade-offs

- **Ocultar errores de programación al capturar excepciones del cliente S3** →
  registrar `exception` con stack trace en el servidor y validar los casos en tests.
- **Normalizar `S3_ENDPOINT` puede enmascarar un host mal escrito** → el fallo de
  bucket o conexión se muestra como advertencia accionable durante el sync.
- **Cambiar errores inesperados de `502` a `500`** → actualizar pruebas y verificar que
  la UI no dependa del código HTTP para elegir el mensaje.
- **El código de error solo viaja en cabecera para los endpoints de un solo ámbito** →
  la UI usa el mensaje; el código queda disponible para diagnóstico y futuros clientes.

## Migration Plan

1. Desplegar API y web juntas; no hay migración de base.
2. La configuración de Coolify ya debe tener `S3_ENDPOINT` con esquema y
   `S3_REGION=eu-central-003`.
3. Reintentar la sincronización desde `/activities` y desde el menú; verificar que las
   actividades se importan y que el FIT se omite con advertencia si S3 falla.
4. Rollback: revertir el despliegue de API y web. No hay datos ni migraciones que
   deshacer.

## Open Questions

- ¿Conviene exponer el estado de S3 en `/health` o en una pantalla de diagnóstico? Se
  puede decidir después sin cambiar este diseño.
