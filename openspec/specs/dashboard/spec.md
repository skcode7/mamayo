# dashboard Specification

## Purpose
Ofrecer un resumen agregado y de solo lectura del entrenamiento, la salud, los planes y las competencias para alimentar la pantalla principal de la plataforma.

## Requirements

### Requirement: Resumen por periodo

La API SHALL exponer `GET /dashboard/summary` con un resumen de solo lectura. El parámetro `days` SHALL ser un entero entre 1 y 90, con valor predeterminado 28. El periodo SHALL incluir el día actual y los `days - 1` días anteriores.

#### Scenario: Periodo predeterminado

- **WHEN** se consulta el resumen sin parámetros
- **THEN** la API responde con `days: 28`
- **AND** el periodo termina en la fecha actual
- **AND** el periodo empieza 27 días antes

#### Scenario: Periodo inválido

- **WHEN** se consulta el resumen con `days=0` o `days=91`
- **THEN** la API responde `422`

### Requirement: Agregados de actividades

El resumen SHALL incluir la cantidad de actividades del periodo, la distancia total, la duración total, el ritmo promedio ponderado por distancia y la FC promedio de las actividades con datos. También SHALL incluir un desglose por tipo de deporte.

#### Scenario: Periodo con actividades

- **WHEN** existen actividades dentro del periodo
- **THEN** la respuesta incluye `count`, `distance_meters` y `duration_seconds`
- **AND** el ritmo promedio se calcula solo con actividades que tienen distancia y duración
- **AND** la FC promedio ignora los valores nulos

#### Scenario: Periodo sin actividades

- **WHEN** no existen actividades dentro del periodo
- **THEN** los totales son `0`
- **AND** los promedios son `null`
- **AND** el desglose por deporte es una lista vacía

### Requirement: Estado de salud

El resumen SHALL incluir el último registro de salud del periodo y los promedios de HRV, FC en reposo, recuperación, sueño y estrés. Los promedios SHALL ignorar los valores nulos y redondearse a enteros.

#### Scenario: Salud disponible

- **WHEN** existen registros de salud en el periodo
- **THEN** la respuesta incluye el registro más reciente y sus indicadores
- **AND** los promedios se calculan solo con los días que tienen cada indicador

#### Scenario: Sin salud en el periodo

- **WHEN** no existen registros de salud en el periodo
- **THEN** el último registro es `null`
- **AND** todos los promedios son `null`

### Requirement: Plan activo y próximas sesiones

El resumen SHALL incluir el plan en progreso más reciente y hasta cinco sesiones agendadas desde la fecha actual, ordenadas por fecha ascendente. Si no hay plan en progreso, el plan activo SHALL ser `null`.

#### Scenario: Plan en progreso

- **WHEN** existe un plan con estado `In progress`
- **THEN** la respuesta incluye sus datos básicos y fechas
- **AND** las próximas sesiones se ordenan desde hoy

#### Scenario: Sin plan en progreso

- **WHEN** no existe un plan en progreso
- **THEN** el plan activo es `null`
- **AND** las próximas sesiones se devuelven igualmente si existen

### Requirement: Actividades y competencias recientes

El resumen SHALL incluir las cinco actividades más recientes y las tres competencias más recientes por fecha. Ninguna de las dos listas SHALL limitarse al periodo consultado.

#### Scenario: Actividades recientes

- **WHEN** existen más de cinco actividades
- **THEN** la respuesta incluye solo las cinco con fecha de inicio más reciente
- **AND** se ordenan de más reciente a más antigua

#### Scenario: Actividad reciente fuera del periodo

- **WHEN** la actividad más reciente es anterior al periodo consultado
- **THEN** sigue apareciendo en la lista de actividades recientes

#### Scenario: Competencias recientes

- **WHEN** existen competencias anteriores al periodo
- **THEN** las tres más recientes por fecha siguen apareciendo en el resumen

### Requirement: Solo lectura y datos crudos excluidos

El resumen SHALL ser de solo lectura y no SHALL requerir conexión con COROS. La respuesta no SHALL incluir payloads crudos, claves S3, URLs firmadas ni contenido de archivos FIT. Si la base no tiene datos, la API SHALL responder `200` con valores vacíos.

#### Scenario: Base sin datos

- **WHEN** se consulta el resumen en una base sin actividades, salud, planes ni competencias
- **THEN** la API responde `200`
- **AND** devuelve totales en cero, listas vacías y objetos nulos

#### Scenario: Respuesta sin datos sensibles

- **WHEN** se consulta el resumen con datos existentes
- **THEN** la respuesta omite `raw_payload_id`, `s3_key` y URLs firmadas

### Requirement: Objetivo semanal en el resumen

El resumen de `GET /dashboard/summary` SHALL incluir `weekly_goal` con el objetivo
vigente, la distancia de running de la semana actual y la de la semana anterior. La
semana SHALL ir de lunes a domingo. Si no hay objetivo, `target_distance_meters`
SHALL ser `null` y las distancias SHALL seguir presentes.

#### Scenario: Objetivo definido

- **WHEN** existe un objetivo semanal
- **THEN** el resumen incluye el objetivo y las dos semanas
- **AND** el porcentaje se puede calcular con la distancia actual

#### Scenario: Sin objetivo

- **WHEN** no existe un objetivo
- **THEN** `weekly_goal.target_distance_meters` es `null`
- **AND** las distancias de la semana actual y anterior se incluyen igualmente

### Requirement: Sincronización manual desde el dashboard

El dashboard SHALL ofrecer una acción **Sincronizar** que ejecute la sincronización
manual completa. SHALL mostrar carga, resultado por ámbito y error sin perder los
datos ya cargados.

#### Scenario: Sincronización correcta

- **WHEN** el usuario activa Sincronizar
- **THEN** la acción queda deshabilitada mientras corre
- **AND** al terminar muestra el resultado y recarga el resumen

#### Scenario: Fallo parcial

- **WHEN** un ámbito falla
- **THEN** muestra el error del ámbito
- **AND** mantiene visible el resto del dashboard

#### Scenario: Sin conexión

- **WHEN** el navegador está sin red
- **THEN** no inicia la petición
- **AND** muestra un mensaje comprensible

#### Scenario: Sin duplicados

- **WHEN** el usuario pulsa varias veces
- **THEN** solo hay una sincronización en curso

### Requirement: Próximo workout no completado

El dashboard SHALL mostrar como próximo workout la primera sesión planificada desde
hoy cuyo estado no sea `Completed`. Si la sesión de hoy ya está completada, SHALL
pasar a la siguiente.

#### Scenario: Sesión de hoy completada

- **WHEN** la sesión planificada de hoy está `Completed`
- **THEN** el dashboard muestra la siguiente sesión no completada
- **AND** no repite la sesión ya hecha

#### Scenario: Sin sesiones pendientes

- **WHEN** no hay sesiones no completadas desde hoy
- **THEN** muestra “Sin sesión planificada”
- **AND** no inventa una sesión

#### Scenario: Sesión futura

- **WHEN** la próxima sesión es el 4-dic y está `Not started`
- **THEN** la tarjeta muestra esa fecha y duración
- **AND** el enlace a COROS sigue disponible

### Requirement: Fecha local del resumen

El resumen SHALL usar la fecha local del perfil para el fin del periodo y para el
progreso semanal. NO SHALL usar la fecha UTC cuando difiera de la local.

#### Scenario: Cambio de día UTC

- **WHEN** en Ecuador es domingo 6 de diciembre a las 20:07
- **AND** en UTC ya es lunes 7 de diciembre
- **THEN** el periodo termina el 6 de diciembre
- **AND** el objetivo semanal corresponde a la semana del 30 de noviembre al 6 de diciembre
