# Design

## Context

El FIT de COROS contiene más datos que el resumen de `querySportRecords`:

- Running 13,5 km: 5.298 registros y 3 laps manuales. Hay FC, ritmo, desnivel,
  cadencia, zancada, potencia y temperatura.
- Fuerza 1-dic: 20 sets con ejercicio, peso, repeticiones, descanso y FC.
- Fuerza 27-nov: 34 sets; confirma el mismo formato.
- Gym cardio: solo duración, FC, calorías y temperatura; velocidad, cadencia y
  potencia llegan en cero.
- `getActivityDetail` agrega esfuerzo percibido, carga, TE aeróbico/anaeróbico, foco y
  performance.

No hay una muestra de ciclismo todavía. Ver `proposal.md` y la delta spec.

## Goals / Non-Goals

**Goals:**

- Guardar métricas FIT agregadas por actividad.
- Guardar laps completos, sets de fuerza y splits agregados.
- Guardar el detalle de COROS para esfuerzo percibido y carga.
- Construir un prompt por deporte con datos reales y sin registros por segundo.
- Mantener el análisis sin razonamiento.

**Non-Goals:**

- Guardar o enviar la serie de registros por segundo.
- Enviar coordenadas GPS, claves S3 o IDs externos.
- Calcular zonas de FC o carga propia sin perfil.
- Interpretar imágenes o capturas.
- Cambiar el proveedor o el modelo de `activity_analysis`.
- Modificar la UI de análisis.

## Decisions

### Fuente de cada dato

El FIT es la fuente principal de métricas medidas. `getActivityDetail` se usa solo
para los campos que no están en el FIT: esfuerzo percibido, carga, TE, foco y
performance. No se mezclan valores duplicados ni se usa el “Moving Average Pace” de
COROS cuando el FIT ya trae ritmo.

### Tabla `activity_fit_metrics`

Un registro por actividad:

- `activity_id` único, FK en cascada.
- `status`: `parsed` o `failed`.
- `parser_version`.
- `summary` JSON.
- `laps` JSON.
- `sets` JSON.
- `splits` JSON.
- `structure` JSON solo con bloques explícitos; vacío para running.
- `error`, `parsed_at`, timestamps.

El resumen incluye distancia, tiempo en movimiento, tiempo total, pausas, ritmo o
velocidad, FC media/máx, cadencia, zancada, potencia, desnivel, temperatura,
calorías, cantidad de registros, RPE y carga. Los campos ausentes quedan en `null`.

### `activities.coros_detail`

Se agrega una columna JSON con:

```json
{
  "parsed": {
    "perceived_effort": "Somewhat Tired",
    "training_load": 257,
    "aerobic_te": 4.1,
    "anaerobic_te": 2.8,
    "training_focus": "Base",
    "performance": "Normal"
  },
  "raw": "texto original de getActivityDetail",
  "fetched_at": "2026-12-02T..."
}
```

El texto crudo se conserva para trazabilidad, pero no se expone en endpoints. La
columna es nullable para actividades sin detalle.

### Carga del detalle en sync

Después de importar actividades, el sync consulta `getActivityDetail` solo para las
que no tienen `coros_detail`. Se limita a 10 por ejecución para no disparar la
latencia ni la cuota; si quedan pendientes, se registra un aviso. Un fallo se registra
como warning y no aborta la sincronización. Un script de backfill completa las
actividades existentes.

### Laps completos y estructura

Se guardan todos los laps, sin recortes ni etiquetas de fase. No se asume que el lap
del medio sea el principal. `structure` solo contiene bloques explícitos, por ejemplo
el bloque `total_body` inicial/final de una sesión de fuerza. Para running queda vacío.

### Splits agregados

Los splits se calculan desde los registros, pero solo se guardan filas agregadas:

- Running: 1 km.
- Ciclismo: 5 km.
- Sin distancia: lista vacía.
- Máximo 50 filas por bloque; si hay más, se agrupan.

No se guarda la serie por segundo.

### Sets de fuerza

Se parsean los mensajes `set`. La categoría y el subtipo se decodifican con el perfil
de `fitdecode`. Si falta el subtipo, el nombre específico queda nulo y no se inventa.
La FC y las calorías se unen desde el lap con el mismo `message_index`.

Los bloques `total_body` inicial/final se marcan como `inicio` y `fin`; sus
repeticiones no se suman al volumen de trabajo. El volumen externo es
`peso × repeticiones` y no incluye peso corporal.

Para el prompt, los sets se agrupan por categoría y subtipo, con un máximo de 12
ejercicios. Si un grupo mezcla subtipos, se indica cuántas series tienen subtipo y
cuántas no.

### Prompt por deporte

El prompt comparte un encabezado con los datos de la actividad y después usa un bloque
según el deporte. La fecha se muestra en hora de Ecuador. Los tiempos se muestran como
`h:mm:ss`, los ritmos como `m:ss /km` y las velocidades como `km/h`.

Bloque de running:

```text
Analiza esta salida de running.

Sesión: Tirada larga
Fecha: 2026-11-29 07:15 (Ecuador)
Distancia: 13,50 km
Duración: 1:28:16 en movimiento; 1:44:31 total
Ritmo: 6:32 /km en movimiento; 7:44 /km total
FC: media 149, máx 170 ppm
Cadencia: 166 spm; zancada: 0,92 m; potencia: 203 W
Desnivel: +103 / -106 m
Temperatura media: 23 °C
Pausas: 6, 16:21 en total; la mayor 14:50
Esfuerzo percibido: Somewhat Tired
Carga COROS: 257; TE aeróbico 4,1; TE anaeróbico 2,8; foco Base; performance Normal
Deriva de FC: +14 ppm entre la primera y la segunda mitad; ritmo estable
Ritmo p10/p50/p90: 5:56 / 6:21 / 7:00 /km

Laps:
1. 1,38 km en 10:00; 7:13 /km; FC 132/151; 160 spm; 185 W; +20 / -15 m
2. 12,00 km en 1:17:23; 6:26 /km; FC 152/170; 166 spm; 206 W; +83 / -91 m
3. 0,12 km en 0:53; 7:20 /km; FC 156/161; 166 spm; 174 W; +0 / -0 m

Splits de 1 km:
...

Notas del usuario:
Sin notas.

Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases:
esfuerzo, ejecución, qué cuidar y una recomendación concreta. No repitas todos
los números; interpreta lo relevante. Si falta un dato, dilo. No des diagnóstico
médico ni inventes datos.
```

Bloque de fuerza:

```text
Analiza esta sesión de fuerza.

Sesión: Lower Body - W2
Fecha: 2026-12-01 05:18 (Ecuador)
Duración: 27:02 en movimiento; 31:29 total
FC: media 93, máx 113 ppm
Calorías: 189 kcal
Temperatura media: 29 °C
Esfuerzo percibido: Easy
Carga COROS: 1; TE aeróbico 0,1; TE anaeróbico 0,0

Métricas del FIT:
- Series de trabajo: 9; descansos: 9
- Trabajo: 134 repeticiones; volumen externo 903 kg·rep (peso × repeticiones; no incluye peso corporal)
- Descanso: 6:04 total, 40 s promedio; relación trabajo/descanso 1,8:1
- Bloques de cuerpo completo: 5:00 al inicio y 5:00 al final; no se cuentan como trabajo
- Fuera de series: 4:28

Ejercicios:
1. Peso muerto (barbell_deadlift): 2×10 @ 11 kg; 220 kg·rep; FC 95/109; descanso medio 33 s.
2. Sentadilla (squat): 2×10 @ 7,5 kg; 150 kg·rep; FC 98/109; descanso medio 48 s.
3. Estabilidad de cadera: 5 series de 15/15/15/29/20; 4,5–10 kg; 533 kg·rep; FC 94/109; descanso medio 41 s. Subtipo informado en 2 series: standing_adduction; en 3 no viene.

Notas del usuario:
Sin notas.

Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases:
carga y volumen, distribución de series y descansos, esfuerzo cardiovascular,
qué cuidar y una recomendación concreta. No repitas todos los números; interpreta
lo relevante. Si falta un dato, dilo. No des diagnóstico médico ni inventes datos.
```

Bloque de ciclismo (provisional, se valida con una salida real):

```text
Analiza esta salida en bicicleta.

Sesión: ...
Fecha: ... (Ecuador)
Distancia: ... km
Duración: ... en movimiento; ... total
Velocidad: media ... km/h; máxima ... km/h
FC: media ..., máx ... ppm
Cadencia: ... rpm
Potencia: media ... W
Desnivel: +... / -... m
Temperatura media: ... °C
Pausas: ...
Esfuerzo percibido: ...
Carga COROS: ...; TE aeróbico ...; TE anaeróbico ...; foco ...; performance ...

Laps:
...

Splits de 5 km:
...

Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases:
esfuerzo, ejecución, qué cuidar y una recomendación concreta. No repitas todos
los números; interpreta lo relevante. Si falta un dato, dilo. No des diagnóstico
médico ni inventes datos.
```

Bloque de gym cardio:

```text
Analiza esta sesión de gym cardio.

Sesión: Gym Cardio
Fecha: ... (Ecuador)
Duración: ...
FC: media ..., máx ... ppm
Calorías: ...
Temperatura media: ... °C
Esfuerzo percibido: Very Easy
Carga COROS: ...; TE aeróbico ...; TE anaeróbico ...

No hay distancia, ritmo, cadencia ni potencia registrados.

Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases:
esfuerzo cardiovascular, continuidad, qué cuidar y una recomendación concreta.
No repitas todos los números; si falta un dato, dilo. No des diagnóstico médico
ni inventes datos.
```

Bloque genérico:

```text
Analiza esta actividad de entrenamiento.

Deporte: ...
Fecha: ... (Ecuador)
Duración: ...
FC: media ..., máx ... ppm
Calorías: ...
Esfuerzo percibido: ...

Métricas FIT disponibles:
- ...

No hay un bloque específico para este deporte.

Notas del usuario:
...

Responde en español de Ecuador con tú y sin voseo, en 4 a 6 frases:
esfuerzo, ejecución, qué cuidar y una recomendación concreta. No repitas todos
los números; si falta un dato, dilo. No des diagnóstico médico ni inventes datos.
```

### Formato y límites

- Los laps se listan completos; máximo 50 filas. Si hay más, se agrupan.
- Los splits se listan completos; máximo 50 filas.
- Los ejercicios de fuerza se agrupan; máximo 12.
- No se incluyen registros por segundo, GPS, claves S3 ni IDs externos.
- No se calculan zonas de FC.
- La respuesta sigue siendo de 4 a 6 frases y no repite todos los números.

### Modelo

Se mantiene `activity_analysis` con `reasoning.effort = none`, `temperature=0.2` y
`max_tokens=2500`.

## Risks / Trade-offs

- **Prompt largo** → límites de 50 laps/splits y 12 ejercicios; el resumen evita
  listar la serie completa.
- **`getActivityDetail` agrega latencia** → solo actividades sin detalle y máximo 10
  por sync; el resto se completa con backfill.
- **Subtipo de ejercicio ausente** → queda nulo; no se inventa el nombre.
- **Repeticiones de `total_body`** → se excluyen del volumen de trabajo.
- **Datos duplicados entre FIT y COROS** → el FIT manda en métricas; COROS solo aporta
  RPE, carga, TE, foco y performance.
- **Ciclismo provisional** → el bloque se valida con una salida real; si el FIT no
  trae potencia o cadencia, se omiten.
- **Backfill costoso** → scripts manuales por lotes; no se ejecutan en cada request.
- **Privacidad** → se envían métricas agregadas; no se envían registros crudos,
  coordenadas ni archivos.

## Migration Plan

1. Agregar `fitdecode`.
2. Crear `activity_fit_metrics` y agregar `activities.coros_detail`.
3. Desplegar parser FIT, parser de detalle, sync, endpoint y prompt por deporte.
4. Ejecutar el backfill de FIT y de detalle.
5. Revisar análisis reales de running, fuerza y gym cardio; validar ciclismo cuando
   exista una salida.
6. Rollback: eliminar la tabla y la columna; el análisis vuelve al prompt básico.

## Open Questions

Ninguna bloqueante. El bloque de ciclismo queda provisional hasta analizar una salida
real, sin cambiar la arquitectura.
