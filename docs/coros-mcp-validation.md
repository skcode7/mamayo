# Validación del acceso a COROS MCP

**Fecha:** 2026-11-29
**Región / URL:** Estados Unidos · `https://mcpus.coros.com/mcp`
**SDK:** `mcp==1.30.0`
**Sonda:** `tools/coros-mcp-probe/`

## Resultado general

**Acceso validado.** La aplicación propia puede autenticarse con DCR, mantener la
sesión, renovarla con rotación de `refresh_token` y consumir las herramientas de
lectura. No se requiere pre-registro ni CIMD.

## Fases

| Fase | Resultado | Detalle |
|---|---|---|
| A. Descubrimiento | Sí | `401` con `resource_metadata`; issuer `https://mcpus.coros.com` |
| A. Registro | DCR | `registration_endpoint: /connect/register`; CIMD no anunciado |
| A. PKCE | Sí | `S256` |
| A. Scopes | Sí | `openid`, `mcp.tools`, `offline_access` |
| B. Inspector | No usado | El login se automatizó con Firefox + Playwright |
| C. Login propio | Sí | Callback local, cliente DCR y sesión persistida |
| C. Reutilización | Sí | Una segunda ejecución no volvió a pedir login |
| D. `refresh_token` | Sí | Entregado en el intercambio |
| D. Renovación | Sí | HTTP `200`; `expires_in` 2591999 (~30 días) |
| D. Rotación | Sí | El servidor entrega un `refresh_token` nuevo |
| E. Herramientas | Sí | 34 herramientas inventariadas |

## Herramientas relevantes

| Necesidad | Herramienta | Resultado |
|---|---|---|
| Actividades | `querySportRecords` | 6 registros en la última semana |
| Detalle de actividad | `getActivityDetail` | Métricas completas |
| Series / vueltas | `queryActivityLapData` | JSON estructurado |
| Salud diaria | `queryDailyHealthData` | Pasos, sueño, estrés, calorías |
| Frecuencia cardíaca | `queryRestingHeartRate` | Serie diaria |
| Sueño / HRV | `querySleepHrv` | Evaluación y serie temporal |
| Fitness | `queryFitnessAssessmentOverview` | VO2max, umbral y predicciones |
| Archivos FIT | `queryActivityFitFileDownloadUrls` | URL S3 válida |
| Archivos FIT (binario) | `downloadActivityFitFiles` | Disponible; no descargado |
| Escritura | `createScheduledWorkout`, `createSingleWorkout`, `createTrainingPlan`, `updateScheduledWorkout`, `updateWorkoutDetails`, `updateTrainingPlan` | `createScheduledWorkout` validado con un workout de prueba |

Se validó la escritura creando un workout de prueba para el **2026-11-30**:
“Prueba MCP - Trote suave”, 10 minutos en Z1. La creación devolvió `isError=False`
y el workout aparece en el calendario. **Queda pendiente eliminarlo desde la app de
COROS**; el MCP no ofrece una herramienta de borrado.

## Formato de respuesta

- `querySportRecords`, `queryDailyHealthData`, `queryRestingHeartRate`, `querySleepHrv`,
  `queryFitnessAssessmentOverview` y `getActivityDetail` devuelven **texto formateado
  para un LLM**, no JSON.
- `queryActivityLapData` devuelve **JSON estructurado** con columnas y vueltas.
- `queryActivityFitFileDownloadUrls` devuelve una URL firmada de `s3.coros.com`.

Implicación: el adaptador `SportsDataSource` necesita una capa de parseo para las
respuestas de texto y debe conservar siempre la respuesta cruda. Las series de
actividad pueden consumirse de forma estructurada.

## Decisiones

1. **Continuar con el adaptador de COROS.** El flujo OAuth y las lecturas necesarias
   funcionan.
2. **Usar DCR.** No hace falta solicitar pre-registro a COROS ni publicar un documento
   CIMD.
3. **Persistir la rotación del `refresh_token`.** Cada renovación puede invalidar el
   token anterior.
4. **Presupuestar parseo de texto.** La lista de actividades y los indicadores de salud
   no son JSON; no asumir un esquema fijo.
5. **Mantener la escritura detrás de aprobación humana.** La creación de un workout
   se validó con autorización explícita; cualquier escritura futura debe conservar ese
   control y evitar efectos no reversibles sin confirmación.

## Pendientes

- Eliminar desde la app de COROS el workout de prueba del 2026-11-30.
- Comparar la ventana de 7 días con la app de COROS (verificación visual del usuario).
- Confirmar el límite diario de descargas FIT antes de diseñar la sincronización.
- Definir el callback HTTPS de producción y el almacenamiento cifrado de tokens en
  PostgreSQL.

## Seguridad

- `.mcp_oauth.json` se creó con permisos `0600`.
- `out/` y `.mcp_oauth.json` están ignorados por Git.
- La sonda no imprime tokens; solo nombres de campos y códigos HTTP.
- Los datos crudos de `out/` son personales y no se versionan.
