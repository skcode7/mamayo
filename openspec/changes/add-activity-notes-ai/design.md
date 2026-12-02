# Design

## Context

Las notas y el análisis IA eran placeholders. La API no tenía proveedor de IA ni
almacenamiento de notas. Se usa `httpx` para OpenRouter y una interfaz propia para
poder cambiar de proveedor. Ver `proposal.md` y las delta specs.

## Goals / Non-Goals

**Goals:**

- Configurar proveedor, modelo y tipo de uso en base de datos.
- Adaptador OpenRouter aislado detrás de una interfaz.
- Notas de texto por actividad.
- Análisis textual con contexto de actividad y notas, guardado para consulta.

**Non-Goals:**

- Audio, transcripción, imagen o multimodal.
- Procesamiento asíncrono o worker.
- UI de administración de modelos; se usan los endpoints.
- Diagnóstico médico o recomendaciones clínicas.

## Decisions

### Tabla `ai_model_config`

Campos: `provider`, `model`, `use_type`, `display_name`, `base_url`, `enabled`,
`is_default`, `settings` JSON, timestamps. Único por proveedor/modelo/tipo. Solo un
default por tipo; la aplicación lo garantiza. La clave no se guarda: se lee de
`OPENROUTER_API_KEY`.

La migración siembra `openrouter` + `deepseek/deepseek-v4.1-flash` como default de
texto, un modelo con descuento. Se puede crear otro modelo vía `POST /ai/models` o
marcarlo default vía `PATCH`.

### Interfaz de proveedor

`AIProvider` recibe modelo, mensajes y settings, y devuelve texto y tokens. El
adaptador `OpenRouterProvider` usa `/chat/completions`, timeout de 60 s, headers de
aplicación y errores controlados. El dominio no conoce OpenRouter.

### Notas

Tabla `activity_notes` con FK en cascada a actividades, contenido de texto y
timestamps. Endpoints anidados bajo `/activities/{id}/notes`. Las notas se ordenan por
creación ascendente. Una actividad eliminada no expone notas.

### Análisis

Tabla `activity_analysis` con actividad, configuración de modelo, proveedor/modelo
snapshot, estado, prompt, contenido, error y tokens. `POST` es sincrónico; si el
proveedor falla se guarda una fila `failed` y se responde `502`. Si falta modelo o
clave se responde `503` sin crear una fila vacía. `GET` devuelve el último análisis.

El prompt incluye deporte, fecha, distancia, duración, ritmo, FC, calorías, series y
notas. Pide 4–6 frases en español de Ecuador, sin diagnóstico médico.

### UI

La acción de notas abre un diálogo con lista, alta, edición y borrado. La acción de
IA abre un diálogo con el último análisis, un botón para generar/regenerar y estados
de carga/error. No se inicia automáticamente al abrir. Ambos diálogos son accesibles
y mobile-first.

### Ajuste de prompt por modelo

`ai_model_config.prompt_append` guarda instrucciones adicionales para ese modelo. El
servicio las agrega al system prompt base separadas por una línea en blanco. No
reemplazan las reglas de español de Ecuador, brevedad y ausencia de diagnóstico
médico; solo las complementan. Es útil para probar estilos o prioridades sin cambiar
código.

### Razonamiento y procesos

`use_type` identifica el proceso (`activity_analysis`, `plan_generation`,
`history_analysis`, `capture_interpretation`, etc.), no una modalidad. Cada proceso
puede tener su propio default. `activity_analysis` usa
`settings.reasoning.effort = "none"` porque el análisis es descriptivo y no necesita
cadena de razonamiento; los procesos que sí se beneficien pueden configurar `low`,
`medium` o superior. El adaptador reenvía el objeto `reasoning` tal cual.

### Verificación

Tests del adaptador con `httpx.MockTransport`, repositorios, servicio con proveedor
falso, router y migración. Playwright para notas y análisis con respuestas mock. La
clave real no está en el repo; sin ella el endpoint devuelve `503`.

## Risks / Trade-offs

- **Latencia del proveedor** → petición sincrónica con timeout; un worker queda para
  después.
- **Costo de IA** → se usa un modelo con descuento y se registran tokens; el usuario
  puede cambiar el default.
- **Privacidad** → los datos de la actividad y notas se envían al proveedor; se
  documenta y la clave no se persiste.
- **Respuestas del modelo** → se guardan para auditar; no se aplican cambios
  automáticos al entrenamiento.
- **OpenRouter sin clave** → el análisis responde `503`; notas y el resto funcionan.

## Migration Plan

1. Crear `ai_model_config`, `activity_notes` y `activity_analysis`.
2. Sembrar el modelo de texto con descuento.
3. Configurar `OPENROUTER_API_KEY` en local/producción.
4. Rollback: eliminar las tres tablas; no afecta actividades ni notas ya guardadas
   fuera de la base.

## Open Questions

Ninguna.
