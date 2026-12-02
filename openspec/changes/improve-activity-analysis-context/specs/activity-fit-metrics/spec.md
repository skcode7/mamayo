# Spec Delta

## ADDED Requirements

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

## MODIFIED Requirements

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
