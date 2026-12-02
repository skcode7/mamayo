# Design

## Context

El prompt actual ya incluye resumen, laps, sets y splits. La comparación con la
respuesta de DeepSeek mostró que el problema no es la cantidad de datos, sino la
forma de presentarlos y la falta de contexto:

- El 26-nov tenía los 4x20 y las recuperaciones en los laps, pero el modelo dijo que
  faltaba la duración de los intervalos.
- No se enviaba el ritmo ajustado (`6:51 /km`), el mejor km (`5:57 /km`) ni la
  cadencia máxima (`212 spm`).
- La subida del km 4 (+31 m) y del km 5 (+22 m) no se destacaba.
- La intención de las notas estaba al final.
- No había objetivo semanal, historial reciente ni próxima sesión.

El análisis del 26-nov con notas fue mucho mejor que el del 29-nov sin notas. Eso
confirma que la intención declarada y el contexto de la semana son señales de alto
valor.

## Goals / Non-Goals

**Goals:**

- Presentar el prompt con secciones y tablas Markdown claras.
- Añadir métricas derivadas que ya existen o se pueden calcular.
- Explicar intervalos y recuperaciones caminando sin inventar.
- Usar el objetivo semanal, el historial y la próxima sesión.
- Separar lectura histórica de recomendación actual.
- Pedir una respuesta en tres secciones.

**Non-Goals:**

- Cambiar el modelo, el razonamiento o el presupuesto de tokens.
- Usar JSON o TOON en la entrada del prompt.
- Crear sesiones nuevas o sincronizar cambios con COROS.
- Cambiar la API pública o la base de datos.
- Modificar la UI de análisis.

## Decisions

### Formato Markdown

El prompt se organiza con encabezados y tablas:

```text
## Contexto de la sesión
- Sesión: ...
- Intención declarada: ...
- Notas: ...

## Resumen
| Dato | Valor |
|---|---|
| Distancia | 5,70 km |
| Tiempo | 40:15 en movimiento; 55:14 total |
| Ritmo | 7:04 /km; ajustado 6:51 /km |
| FC | 141 media / 156 máx; objetivo declarado 135–145 |
| Cadencia | 156 media / 212 máx |
| Desnivel | +66 / -41 m; subida principal km 4–5 |
| Pausas | 5, 15:00; la mayor 10:22 |

## Calidad
| Intervalo | Ritmo | FC | Cadencia | Potencia |
|---|---|---|---|---|
| 1 | 4:48 /km | 120/135 | 170 spm | 228 W |
| 2 | 3:37 /km | 138/149 | 200 spm | 277 W |
| 3 | 3:55 /km | 142/147 | 176 spm | 248 W |
| 4 | 3:44 /km | 147/151 | 180 spm | 249 W |

Recuperaciones caminando: 60 s a 9:58–12:06 /km.

## Laps
| # | km | Tiempo | Ritmo | FC | Cadencia | Potencia | Desnivel |
|---|---|---|---|---|---|---|---|

## Splits
| # | km | Tiempo | Ritmo | FC | Desnivel |
|---|---|---|---|---|---|

## Contexto histórico (semana de la actividad)
- Objetivo: 15 km
- Acumulado: 19,2 km (128%)
- Semana anterior: ...
- Historial: 2 runs, 2 fuerza, 1 gym cardio
- Próxima sesión tras la actividad: 27-nov, fuerza, 48 min

## Contexto actual (recomendación)
- Semana actual: ...
- Próxima sesión desde hoy: ...
```

Se elige Markdown y no JSON/TOON porque el modelo necesita leer e interpretar, no
parsear. La comparación de tokens del bloque de laps/splits mostró:

| Formato | Tokens aproximados |
|---|---:|
| Texto actual | 625 |
| TOON | 435 |
| JSON compacto | 1.528 |
| JSON indentado | 2.286 |

TOON ahorra tokens, pero añade un formato menos común. Markdown es claro, legible y
suficientemente compacto. Si en el futuro el bloque crece mucho, se puede evaluar
TOON, pero no en este cambio.

### Métricas derivadas

Se agregan al parser o al prompt:

- `ritmo ajustado` y `mejor km` desde `getActivityDetail`.
- `cadencia máxima` y `velocidad máxima` por lap desde el FIT.
- `subida principal` por split o por mitad.
- `recuperación caminando` por lap (ritmo lento + cadencia baja).

No se inventan valores. Si el FIT o el detalle no los traen, se omiten.

### Bloque de calidad

Se activa solo cuando hay notas que declaran intervalos y laps que coinciden:

- Notas con `4x20`, `intervalos`, `series` o `remate`.
- Laps cortos de 20–30 s con ritmo claramente más rápido que el trote principal.
- Recuperaciones de 30–90 s con ritmo lento y cadencia baja.

Si no se cumple, se listan los laps sin etiqueta de calidad. No se infiere un
entrenamiento de series solo por ver laps cortos.

### Intención primero

Las notas se muestran al inicio. Si mencionan FC, pace o series, se pide comparar los
datos contra esa intención. Si no hay notas, se escribe “sin intención declarada” y no
se inventa un objetivo.

### Contexto histórico y actual

- **Histórico:** semana que contiene la actividad. Se usa
  `WeeklyGoalService.progress(activity_date)` para objetivo, acumulado y semana
  anterior. El historial reciente cubre 14 días antes de la actividad.
- **Actual:** `WeeklyGoalService.progress(today)` para la semana actual. La próxima
  sesión se busca desde hoy.
- **Próxima sesión histórica:** primera `scheduled_workout` posterior a la actividad.
- **Próxima sesión actual:** primera `scheduled_workout` desde hoy.

El prompt etiqueta ambos bloques. La lectura de la sesión usa el contexto histórico; la
recomendación usa el actual.

### Próxima sesión y datos disponibles

Se muestra fecha, deporte, duración y nombre. Si el nombre es un código como `P10574`,
se indica que no hay detalle de ejercicios. No se inventa “tren inferior” ni un tipo de
sesión que no esté en los datos.

Si no hay sesión planificada, se dice explícitamente y la recomendación se limita a lo
observado.

### Respuesta

Tres secciones breves:

1. Lectura de la sesión: qué pasó y por qué.
2. Lo que hiciste bien y qué cuidar.
3. Para la próxima: ajuste concreto usando el contexto actual.

Se permiten 250–350 palabras. No se repiten todos los números y no se afirma que falta
un dato que aparece en las tablas.

### Modelo

No se cambia `activity_analysis`, `reasoning.effort=none` ni `max_tokens=2500`. Si se
quiere probar un modelo más fuerte o un razonamiento bajo, será una evaluación aparte.

## Risks / Trade-offs

- **Contexto histórico confuso** → bloques separados y etiquetados; la recomendación
  usa solo el contexto actual.
- **Plan con códigos** → se muestra el código y se declara que falta detalle; no se
  inventan ejercicios.
- **Detección de calidad incorrecta** → reglas conservadoras y necesidad de notas;
  si no es claro, no se etiqueta.
- **Prompt más largo** → tablas compactas y límites actuales de 50 laps/splits y 12
  ejercicios.
- **Objetivo semanal inexistente** → se indica “sin objetivo” y no se usa el actual
  como si hubiera estado vigente.
- **Contexto de la semana actual en una actividad antigua** → se muestra como contexto
  actual para la recomendación, no como parte de la lectura histórica.

## Migration Plan

No hay migración de base de datos. El cambio es de composición del prompt y consultas
de lectura. Rollback: volver al prompt anterior; no hay datos que deshacer.

## Open Questions

Ninguna bloqueante. La próxima sesión se calcula desde la actividad para la lectura y
desde hoy para la recomendación, como se acordó.
