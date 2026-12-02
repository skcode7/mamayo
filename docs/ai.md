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
```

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

**User prompt:** se arma por deporte con las métricas agregadas de
`activity_fit_metrics` y el detalle de COROS:

- Running: resumen, laps completos, splits de 1 km, pausas, deriva de FC y
  percentiles de ritmo.
- Fuerza: series de trabajo y descanso, ejercicios agrupados, repeticiones, volumen,
  descansos y bloques inicial/final.
- Ciclismo: distancia, velocidad, FC, cadencia, potencia, desnivel, laps y splits.
- Gym cardio: duración, FC, calorías, temperatura, esfuerzo percibido y TE.
- Otro deporte: resumen disponible en un bloque genérico.

Ejemplo abreviado de running:

```text
Analiza esta salida de running.

Sesión: Tirada larga
Fecha: 2026-11-29 07:15 (Ecuador)
Distancia: 13,50 km
Duración: 1:28:16 en movimiento; 1:44:31 total
Ritmo: 6:32 /km en movimiento; 7:44 /km total
FC: media 149, máx 170 ppm
Pausas: 6, 16:21 en total; la mayor 14:50
Esfuerzo percibido: Somewhat Tired
Carga COROS: 257; TE aeróbico 4,1; TE anaeróbico 2,8

Laps: ...
Splits de 1 km: ...
```

El esfuerzo percibido, la carga y el TE vienen de `getActivityDetail`, no del FIT. Si
faltan, el prompt lo indica y no inventa valores. Ver
[`docs/fit-metrics.md`](fit-metrics.md).

El resultado se guarda en `activity_analysis` junto con el modelo, el proveedor, el
prompt y los tokens. El prompt base y el append buscan un análisis breve; si cambias
mucho el append, revisa que el modelo siga devolviendo texto útil.

## Análisis de actividad

```http
POST /activities/{id}/analysis
GET  /activities/{id}/analysis
```

`POST` genera el análisis de forma sincrónica con el modelo default de
`activity_analysis` y lo guarda. El prompt incluye datos de la actividad, sus notas y
las métricas FIT y el detalle de COROS disponibles. La respuesta debe ser breve, en
español de Ecuador y sin diagnóstico médico.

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

Cada proceso puede tener su propio modelo, settings, `prompt_append` y default. Esta
versión solo ejecuta `activity_analysis`; los demás quedan preparados en la tabla y
en la API de configuración.
