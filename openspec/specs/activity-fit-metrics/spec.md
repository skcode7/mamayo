# activity-fit-metrics Specification

## Purpose
Extraer del FIT métricas agregadas de running, fuerza, ciclismo y gym cardio, y usar
un resumen por deporte para enriquecer el análisis con IA sin enviar registros por
segundo.

## Requirements

### Requirement: Resumen FIT por actividad

La API SHALL parsear `session` y `lap` de un FIT y guardar un resumen con distancia,
tiempos, pausas, ritmo o velocidad, FC media/máx, cadencia, zancada, potencia,
desnivel, temperatura y calorías. Los campos ausentes SHALL quedar nulos.

#### Scenario: Running con métricas completas

- **WHEN** el FIT contiene sesión, laps y registros
- **THEN** el resumen incluye distancia, tiempo en movimiento, tiempo total, ritmo,
  FC, cadencia, zancada, potencia, desnivel y temperatura

#### Scenario: Fuerza o gym cardio

- **WHEN** el deporte no registra distancia ni ritmo
- **THEN** esos campos quedan nulos
- **AND** el resumen conserva duración, FC, calorías y temperatura

#### Scenario: Métricas opcionales ausentes

- **WHEN** el dispositivo no registra cadencia, potencia o zancada
- **THEN** esos campos quedan en `null`
- **AND** el parser no falla

### Requirement: Laps completos sin fases inventadas

La API SHALL guardar todos los laps con distancia, duración, ritmo o velocidad, FC
media/máx, desnivel, cadencia, zancada y potencia. No SHALL etiquetar fases por la
posición del lap.

#### Scenario: Tres laps manuales

- **WHEN** el FIT tiene tres laps de distinta duración
- **THEN** se guardan los tres en orden
- **AND** el prompt los lista completos sin etiquetarlos como calentamiento, principal
  o vuelta a la calma

#### Scenario: Muchos laps

- **WHEN** el FIT tiene muchos laps o splits
- **THEN** se guardan todos
- **AND** el prompt los incluye sin asumir que el lap del medio es el principal

#### Scenario: Sin laps

- **WHEN** el FIT no contiene laps útiles
- **THEN** se conserva el resumen de sesión
- **AND** la lista de laps queda vacía

### Requirement: Sets de fuerza

La API SHALL parsear los mensajes `set` y guardar tipo, ejercicio, subtipo,
repeticiones, peso, duración, descanso y FC del lap. Un subtipo ausente SHALL quedar
nulo. Los bloques `total_body` inicial/final SHALL marcarse como bloques, no como
trabajo.

#### Scenario: Ejercicio con peso

- **WHEN** el set tiene categoría, peso y repeticiones
- **THEN** se guardan ejercicio, peso, repeticiones, duración y descanso posterior

#### Scenario: Peso corporal o por tiempo

- **WHEN** el set no tiene peso
- **THEN** el peso queda nulo
- **AND** si no hay repeticiones se conserva la duración

#### Scenario: Subtipo ausente

- **WHEN** el set tiene categoría pero no subtipo
- **THEN** el subtipo y el nombre específico quedan nulos
- **AND** no se inventa un ejercicio

#### Scenario: Bloques total_body

- **WHEN** el primer o el último set es `total_body`
- **THEN** se marca como bloque inicial o final
- **AND** sus repeticiones no se suman al volumen de trabajo

### Requirement: Splits agregados

La API SHALL calcular splits de 1 km para running y de 5 km para ciclismo desde los
registros y guardar solo filas agregadas. No SHALL guardar ni enviar la serie por
segundo. Sin distancia, los splits quedan vacíos.

#### Scenario: Splits de running

- **WHEN** el FIT de running tiene distancia y registros
- **THEN** se calculan splits de 1 km con tiempo, ritmo, FC y desnivel

#### Scenario: Splits de ciclismo

- **WHEN** el FIT de ciclismo tiene distancia y registros
- **THEN** se calculan splits de 5 km con tiempo, velocidad, FC, cadencia, potencia y
  desnivel

#### Scenario: Deporte sin distancia

- **WHEN** la actividad no tiene distancia
- **THEN** no se calculan splits
- **AND** el prompt no los menciona

### Requirement: Serie de FC por minuto

El parser SHALL agregar los registros de FC en buckets de un minuto con cantidad de
muestras, promedio, mínimo y máximo. La serie SHALL guardarse con las métricas de la
actividad y SHALL quedar vacía si no hay FC. La serie NO SHALL guardar la frecuencia
segundo a segundo.

#### Scenario: Gym cardio con FC

- **WHEN** el FIT tiene registros de FC y no tiene distancia
- **THEN** se guardan los buckets por minuto con promedio, mínimo y máximo
- **AND** el resumen conserva la FC y no inventa distancia ni ritmo

#### Scenario: Running con FC

- **WHEN** el FIT de running tiene registros de FC
- **THEN** la serie se guarda junto con laps y splits
- **AND** no reemplaza las métricas existentes

#### Scenario: Sin FC

- **WHEN** el FIT no tiene registros de FC
- **THEN** la serie queda vacía
- **AND** el parseo no falla

### Requirement: Almacenamiento y backfill

La API SHALL guardar un registro por actividad con resumen, laps, sets, splits, bloques
explícitos, versión del parser y estado. Reparsear SHALL actualizar el registro. El sync
SHALL parsear el FIT descargado y el backfill SHALL procesar las actividades existentes.
Cuando la versión guardada sea anterior a la del parser, el sync o el backfill SHALL
reparsear el FIT aunque ya esté marcado como `parsed`.

#### Scenario: Sync con FIT nuevo

- **WHEN** se descarga un FIT
- **THEN** se parsea y se guarda su registro
- **AND** un error de parseo no aborta la sincronización

#### Scenario: Backfill

- **WHEN** se ejecuta el backfill
- **THEN** procesa actividades con FIT y sin métricas
- **AND** informa cuántas se parsearon, omitieron y fallaron

#### Scenario: Reparseo

- **WHEN** se vuelve a parsear una actividad
- **THEN** se actualiza el registro existente
- **AND** no se duplica

#### Scenario: Versión anterior del parser

- **WHEN** una actividad está `parsed` con una versión anterior
- **THEN** el sync o el backfill relee el FIT y actualiza sus métricas
- **AND** conserva la actividad aunque el reparseo falle

#### Scenario: FIT inválido

- **WHEN** el archivo no se puede leer
- **THEN** se registra el error sin borrar la actividad
- **AND** el análisis puede seguir con los datos básicos

### Requirement: Consulta de métricas FIT

La API SHALL exponer `GET /activities/{id}/fit-metrics` con el resumen, los laps, los
sets y los splits. No SHALL exponer registros por segundo, coordenadas, payloads
crudos ni claves S3.

#### Scenario: Métricas disponibles

- **WHEN** la actividad tiene métricas parseadas
- **THEN** se devuelve el resumen, todos los laps, los sets y los splits disponibles

#### Scenario: Sin métricas

- **WHEN** la actividad no tiene FIT parseado o el parseo falló
- **THEN** la API responde `404` con un mensaje claro

#### Scenario: Datos no expuestos

- **WHEN** se consultan las métricas
- **THEN** la respuesta no incluye registros por segundo, GPS ni claves S3

### Requirement: Resumen común del prompt

El prompt SHALL incluir deporte, sesión, fecha local, distancia, tiempo en movimiento,
tiempo total, pausas, ritmo o velocidad, FC media/máx, cadencia, zancada, potencia,
desnivel, temperatura, esfuerzo percibido, carga y TE cuando existan.

#### Scenario: Running con resumen

- **WHEN** hay métricas de running
- **THEN** el prompt incluye distancia, tiempos, pausas, ritmo, FC, cadencia, zancada,
  potencia, desnivel y temperatura

#### Scenario: Fuerza con resumen

- **WHEN** hay métricas de fuerza
- **THEN** el prompt incluye tiempos, FC, calorías, temperatura, series de trabajo,
  descansos, repeticiones y volumen externo

#### Scenario: Detalle de COROS ausente

- **WHEN** la actividad no tiene esfuerzo percibido o carga
- **THEN** el prompt omite esos campos
- **AND** indica que no hay dato en lugar de inventarlo

### Requirement: Bloques por deporte

El prompt SHALL usar bloques separados para running, fuerza, ciclismo y gym cardio.
Running y ciclismo incluirán laps y splits; fuerza incluirá series y ejercicios; gym
cardio solo el resumen. Otro deporte SHALL usar un bloque genérico.

#### Scenario: Running

- **WHEN** el deporte es running
- **THEN** el bloque incluye laps completos, splits, pausas y detalle de FC, ritmo y
  desnivel

#### Scenario: Fuerza

- **WHEN** el deporte es fuerza
- **THEN** el bloque incluye ejercicios, series, repeticiones, peso, volumen, descansos
  y bloques inicial/final

#### Scenario: Ciclismo

- **WHEN** el deporte es ciclismo
- **THEN** el bloque incluye distancia, velocidad, FC, cadencia, potencia, desnivel,
  laps y splits

#### Scenario: Gym cardio

- **WHEN** el deporte es gym cardio
- **THEN** el bloque incluye duración, FC, calorías, temperatura y esfuerzo percibido
- **AND** no inventa distancia, ritmo ni potencia

#### Scenario: Otro deporte

- **WHEN** el deporte no es uno de los cuatro
- **THEN** se usa un bloque genérico con el resumen disponible

### Requirement: Límites y seguridad del prompt

El prompt no SHALL incluir registros por segundo, coordenadas, claves S3 ni IDs
externos. No SHALL calcular zonas de FC sin perfil. SHALL pedir tres secciones breves:
lectura de la sesión, qué cuidar y para la próxima. No SHALL afirmar que falta un dato
que aparece en laps, splits o sets. No SHALL inventar sesiones ni diagnósticos médicos.

#### Scenario: Datos crudos

- **WHEN** se construye el prompt
- **THEN** no incluye la serie de registros, coordenadas ni claves de almacenamiento

#### Scenario: Dato faltante

- **WHEN** falta una métrica que no está en las tablas
- **THEN** el prompt pide decirlo
- **AND** no se completa con un valor inventado

#### Scenario: Dato presente en laps

- **WHEN** la duración o el ritmo de un intervalo aparece en laps o splits
- **THEN** el prompt no afirma que ese dato falta
- **AND** la instrucción pide usarlo

#### Scenario: Formato de respuesta

- **WHEN** se genera el análisis
- **THEN** la instrucción pide tres secciones breves y una recomendación concreta
- **AND** prohíbe repetir todos los números y emitir diagnósticos médicos

### Requirement: Modelo sin razonamiento

El análisis SHALL seguir usando el modelo default de `activity_analysis` con
`settings.reasoning.effort = none` y el presupuesto de tokens existente.

#### Scenario: Análisis de actividad

- **WHEN** se genera un análisis
- **THEN** el proveedor recibe `reasoning.effort = none`
- **AND** no se cambia el modelo ni el máximo de tokens

### Requirement: Métricas derivadas de interpretación

El prompt SHALL incluir ritmo ajustado o esfuerzo, mejor kilómetro, cadencia máxima,
velocidad máxima y la subida principal cuando existan. Si no existen, SHALL omitirlos
sin inventar valores.

#### Scenario: Running con detalle de COROS

- **WHEN** la actividad tiene ritmo ajustado y mejor kilómetro
- **THEN** el prompt muestra ambos junto al ritmo medio
- **AND** explica que el ajuste considera el desnivel

#### Scenario: Intervalos con cadencia máxima

- **WHEN** los laps tienen cadencia máxima y velocidad máxima
- **THEN** el prompt incluye ambos datos en la tabla de laps
- **AND** el bloque de calidad los usa para describir los intervalos

#### Scenario: Dato derivado ausente

- **WHEN** falta el ritmo ajustado o la cadencia máxima
- **THEN** el prompt omite ese campo
- **AND** no lo reemplaza con un valor inventado

### Requirement: Bloque de calidad y recuperación

El prompt SHALL identificar intervalos y recuperaciones caminando cuando las notas y
los laps lo permitan. Si el patrón no es claro, SHALL listar los laps sin etiquetarlos
como calidad o recuperación.

#### Scenario: Cuatro por veinte

- **WHEN** las notas declaran 4x20 y los laps muestran cuatro esfuerzos cortos
- **THEN** el prompt agrupa los cuatro ritmos, la cadencia máxima y la potencia
- **AND** separa las recuperaciones caminando con su duración y ritmo

#### Scenario: Sin notas de calidad

- **WHEN** no hay una intención declarada de intervalos
- **THEN** el prompt no inventa un bloque de calidad
- **AND** muestra los laps disponibles

#### Scenario: Recuperación caminando

- **WHEN** un lap tiene ritmo lento y cadencia baja entre esfuerzos
- **THEN** el prompt lo identifica como recuperación caminando
- **AND** no lo confunde con una pausa del cronómetro

### Requirement: Intención declarada al inicio

El prompt SHALL mostrar las notas o la intención declarada antes de las tablas de
laps y splits. Si no hay notas, SHALL indicar que no hay intención declarada.

#### Scenario: Notas con objetivo

- **WHEN** las notas mencionan un rango de FC, un pace o un remate
- **THEN** el prompt muestra esa intención al inicio
- **AND** pide comparar los datos con ese objetivo

#### Scenario: Actividad sin notas

- **WHEN** la actividad no tiene notas
- **THEN** el prompt indica “sin intención declarada”
- **AND** no inventa un objetivo

### Requirement: Formato Markdown del prompt

El prompt SHALL usar encabezados y tablas Markdown para resumen, laps, splits, sets y
calidad. No SHALL usar JSON ni TOON para la entrada del análisis.

#### Scenario: Tabla de laps

- **WHEN** el deporte es running o ciclismo
- **THEN** los laps se muestran en una tabla con columnas identificadas
- **AND** no se repiten unidades innecesarias en cada fila

#### Scenario: Tabla de fuerza

- **WHEN** el deporte es fuerza
- **THEN** los ejercicios se muestran en una tabla con series, repeticiones, peso,
  volumen, descanso y FC

#### Scenario: Sin formatos de datos

- **WHEN** se construye el prompt
- **THEN** no aparece un bloque JSON ni TOON
- **AND** la información queda separada por secciones legibles
