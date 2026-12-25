# IA y proveedores

La plataforma usa una interfaz propia de generación de texto. El proveedor inicial es
OpenRouter, pero el dominio no depende de su formato: se puede agregar otro adaptador
sin cambiar notas, análisis ni dashboard.

## Configuración de modelos

Tabla `ai_model_config`:

| Campo | Uso |
|---|---|
| `provider` | `openrouter` u otro proveedor con adaptador |
| `model` | Identificador del modelo |
| `use_type` | Proceso: `activity_analysis`, `plan_generation`, `history_analysis`, `capture_interpretation`, etc. |
| `display_name` | Nombre legible |
| `base_url` | URL base del proveedor |
| `enabled` | Si se puede usar |
| `is_default` | Default del tipo de uso |
| `settings` | Temperatura, tokens máximos u opciones del adaptador |
| `prompt_append` | Instrucciones extra para el system prompt de ese modelo |

La clave de API **no** se guarda en la tabla. OpenRouter la toma de
`OPENROUTER_API_KEY`.

La migración siembra un modelo para `activity_analysis` con descuento:

```text
openrouter / deepseek/deepseek-v4.1-flash
settings: {"temperature": 0.2, "max_tokens": 2500, "reasoning": {"effort": "none"}}
```

El análisis de actividad no razona: con datos simples no aporta y consume tokens. El
proveedor recibe `reasoning: {"effort": "none"}`. Para procesos que sí se benefician
del razonamiento, como `plan_generation` o `history_analysis`, se puede crear otra
configuración con `reasoning: {"effort": "medium"}` o el nivel que corresponda.

`max_tokens=2500` deja margen suficiente para la respuesta visible. Si un modelo
devuelve contenido vacío con `finish_reason=length`, sube `max_tokens` o elige un
modelo sin razonamiento.

## Endpoints

```http
GET  /ai/models?use_type=activity_analysis
POST /ai/models
PATCH /ai/models/{id}
DELETE /ai/models/{id}
```

`DELETE` responde `204` y elimina la configuración. Si era el default, su tipo de uso
queda sin default: el sistema no elige otro en silencio. Un id inexistente responde
`404`. Ninguna respuesta incluye la clave de API.

```bash
curl "http://localhost:8000/ai/models?use_type=activity_analysis"

curl -X POST "http://localhost:8000/ai/models" \
  -H "Content-Type: application/json" \
  -d '{
    "provider":"openrouter",
    "model":"google/gemini-3.7-flash",
    "use_type":"activity_analysis",
    "display_name":"Gemini 3.7 Flash",
    "base_url":"https://openrouter.ai/api/v1",
    "enabled":true,
    "is_default":true,
    "settings":{"temperature":0.2,"max_tokens":2500,"reasoning":{"effort":"none"}},
    "prompt_append":"Prioriza señales de recuperación y evita tecnicismos."
  }'

curl -X PATCH "http://localhost:8000/ai/models/2" \
  -H "Content-Type: application/json" \
  -d '{"is_default":true}'
```

Solo puede haber un default por `use_type`. Marcar otro como default desmarca el
anterior.

## OpenRouter local

Agregar al `.env`:

```env
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_APP_NAME=Mamayo
OPENROUTER_SITE_URL=http://localhost:5173
```

La colección de modelos con descuento está en
<https://openrouter.ai/collections/discounted-models>. Para cambiar el modelo local,
crear o marcar otro como default. No hace falta tocar código si el proveedor ya tiene
adaptador.

## Cómo se arma el prompt

El servicio envía dos mensajes:

**System prompt base:**

```text
Eres un asistente de entrenamiento de running, fuerza, ciclismo y gym cardio. Analiza
datos deportivos con lenguaje claro y práctico. Distingue entre datos medidos y datos
ausentes: no inventes ejercicios, pesos, distancias ni métricas. Escribe en español de
Ecuador usando tú; no uses voseo (por ejemplo, escribe 'cuida', no 'cuidá'). No des
diagnósticos médicos.
```

Si el modelo tiene `prompt_append`, se agrega al final del system prompt separado por
una línea en blanco. Sirve para direccionar el estilo o las prioridades de ese
modelo, sin reemplazar las reglas base. El modelo sembrado incluye un append que
refuerza el español de Ecuador y evita el voseo.

**User prompt:** se arma en Markdown, por deporte, con las métricas agregadas de
`activity_fit_metrics`, el detalle de COROS y el contexto de la semana.

Bloques:

- Contexto de la sesión: intención declarada y retroalimentación del usuario, cada
  una en su sección.
- Resumen en tabla: distancia, tiempos, ritmo ajustado, mejor km, FC, cadencia
  media/máx, desnivel, subida principal, temperatura, RPE, carga y TE.
- Calidad: intervalos y recuperaciones caminando cuando las notas y los laps lo
  permiten.
- Laps y splits en tablas.
- Ejercicios de fuerza en tabla.
- Retroalimentación por ejercicio debajo de la tabla, cuando existe.
- Contexto histórico: semana de la actividad, objetivo, progreso, semana anterior,
  historial de 14 días y próxima sesión después de la actividad.
- Contexto actual: semana actual, objetivo, progreso, historial de 7 días y próxima
  sesión desde hoy.

Ejemplo abreviado:

```markdown
## Contexto de la sesión
- Sesión: Trote en Asfalto
- Fecha: 2026-11-26 09:23 (Ecuador)
- Intención declarada:
  - Workout de 5k con FC 135–145; remate 4x20; cambiar a pace.
- Retroalimentación del usuario:
  - Las últimas dos series costaron; el calor pesó.

## Resumen
| Dato | Valor |
|---|---|
| Distancia | 5,70 km |
| Ritmo | 7:04 /km; ajustado 6:51 /km |
| FC | media 141 / máx 156 ppm |
| Cadencia | media 156 spm / máx 212 spm |
| Desnivel | +66 / -41 m; subida principal km 4, km 5 |

## Calidad
| # | Ritmo | FC | Cadencia media/máx | Potencia |
|---|---|---|---|---|
| 1 | 4:48 /km | 120/135 | 170/192 spm | 228 W |
| 2 | 3:37 /km | 138/149 | 200/212 spm | 277 W |

## Contexto histórico (semana de la actividad)
- Semana: 2026-11-23 a 2026-11-29
- Objetivo: sin objetivo registrado; acumulado 19,2 km
- Próxima sesión tras la actividad: 2026-11-27 · Fuerza · 48 min · P10574

## Contexto actual (para la recomendación)
- Semana actual: 2026-11-30 a 2026-12-06
- Objetivo: 15 km; acumulado 0 km (0%)
- Próxima sesión desde hoy: 2026-12-02 · Fuerza · 47 min · P11873
```

La respuesta se pide en tres secciones: lectura de la sesión, qué cuidar y para la
próxima. El esfuerzo percibido, la carga y el TE vienen de `queryActivitySummary`, no
del FIT. Si faltan, el prompt lo indica y no inventa valores. Ver
[`docs/fit-metrics.md`](fit-metrics.md).

Cuando hay un workout planificado compatible, el prompt agrega una tabla de **fases**
con su etiqueta, objetivo, intensidad y métricas medidas; no etiqueta laps por posición.
Para gym cardio agrega **frecuencia cardíaca** con resumen, zonas y buckets de 5 minutos,
y aclara que no hay distancia ni ritmo. La retroalimentación por fase o lap se muestra
junto a su segmento. Ver [`docs/session-detail.md`](session-detail.md).

El resultado se guarda en `activity_analysis` junto con el modelo, el proveedor, el
prompt y los tokens. El prompt base y el append buscan un análisis breve; si cambias
mucho el append, revisa que el modelo siga devolviendo texto útil.

## Análisis de actividad

```http
POST /activities/{id}/analysis
GET  /activities/{id}/analysis
```

`POST` genera el análisis de forma sincrónica con el modelo default de
`activity_analysis` y lo guarda. El prompt incluye datos de la actividad, sus notas,
las métricas FIT, el detalle de COROS, la retroalimentación de la sesión, la
retroalimentación por ejercicio y el contexto histórico/actual. La respuesta se pide
en tres secciones, en español de Ecuador y sin diagnóstico médico.

Estados:

- `201`: análisis completado.
- `404`: actividad inexistente o eliminada.
- `502`: el proveedor falló; queda un registro fallido con el error.
- `503`: no hay modelo default o falta `OPENROUTER_API_KEY`.

No hay procesamiento asíncrono en esta etapa. Si el proveedor tarda, la petición
espera hasta el timeout del adaptador.

## Tipos de uso

`use_type` direcciona procesos, no modalidades:

| Uso | Estado |
|---|---|
| `activity_analysis` | Implementado; razonamiento desactivado |
| `plan_generation` | Futuro; puede usar razonamiento |
| `history_analysis` | Futuro; puede usar razonamiento |
| `capture_interpretation` | Futuro; imágenes/capturas |
| `workout_generation` | Preparado; sin llamadas todavía. Su default debe usar `reasoning.effort` `low` o `medium` |

Cada proceso puede tener su propio modelo, settings, `prompt_append` y default. Esta
versión solo ejecuta `activity_analysis`; los demás quedan preparados en la tabla y
en la API de configuración.

`workout_generation` tiene modelo propio: no reutiliza el default de
`activity_analysis`. Si no tiene default, el proceso debe responder que falta
configuración en lugar de usar otro tipo de uso.

## Ajustes de IA

`/settings/ai` (menú de usuario → **Ajustes de IA**) administra los modelos por tipo de
uso:

- Lista cada tipo con su default; un tipo con modelos y sin default muestra un aviso.
- Un solo **Agregar modelo** en la cabecera; el formulario permite elegir el tipo de uso.
- Crear y editar: proveedor, modelo y tipo de uso al crear (en edición se bloquean),
  nombre, URL base, temperatura (0–2), tokens máximos, razonamiento (`none`, `low`,
  `medium` o `high`) e instrucción adicional.
- Habilitar o deshabilitar, marcar como default y eliminar. Eliminar pide confirmación.
- El modal queda centrado en escritorio y móvil.

La página no permite ingresar claves ni proveedores nuevos. Al editar, los `settings`
conservan las claves que la pantalla no muestra.

Para un plan posterior queda consultar el catálogo de modelos de OpenRouter y recomendar
modelos por ámbito (razonador, rápido, estructurado, eficiente) con costo y antigüedad.

## Sugerencia de workout

Inicio puede generar una propuesta para el día siguiente con el modelo default de
`workout_generation`. Usa el contexto de perfil, preferencias y carga, y al aprobar crea
una sesión local sin escribir en COROS. Ver [`docs/workout-suggestion.md`](workout-suggestion.md).
