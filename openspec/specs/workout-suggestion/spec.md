# workout-suggestion Specification

## Purpose

Generar, guardar y aprobar una propuesta de workout para el día siguiente usando el
perfil, las preferencias y el historial del usuario, y convertirla en una sesión local
lista para la fase de escritura en COROS.

## Requirements

### Requirement: Generación de la sugerencia

La API SHALL exponer `POST /workouts/suggestions` para generar una sugerencia. SHALL usar
el default habilitado de `workout_generation` y el contexto de perfil, preferencias,
carga y calendario. La fecha objetivo SHALL ser el día siguiente local del perfil, salvo
que se indique otra. Si no hay modelo o clave, SHALL responder `503` sin crear una
sugerencia vacía.

#### Scenario: Generación con contexto

- **WHEN** existe modelo de `workout_generation` y no hay sesión planificada para mañana
- **THEN** la API genera una propuesta y la guarda como `pending`
- **AND** no escribe en COROS ni crea todavía una sesión local

#### Scenario: Sin configuración

- **WHEN** no hay default habilitado de `workout_generation` o falta la clave
- **THEN** la API responde `503` con un mensaje accionable
- **AND** no guarda una sugerencia vacía

#### Scenario: Ya hay sesión planificada

- **WHEN** ya existe una sesión planificada para la fecha objetivo
- **THEN** la API responde `409`
- **AND** no reemplaza la sesión existente

#### Scenario: Error del proveedor

- **WHEN** el proveedor falla o devuelve una respuesta inválida
- **THEN** la API responde `502`
- **AND** conserva un registro fallido con el error para diagnóstico

### Requirement: Propuesta estructurada

La sugerencia SHALL incluir deporte, fecha, duración estimada, intensidad global, lista
de fases con objetivo e intensidad, y una justificación breve. Las fases SHALL usar
distancias o tiempos y no SHALL inventar datos que el contexto no respalde.

#### Scenario: Propuesta de running

- **WHEN** la sugerencia es de running
- **THEN** incluye fase de calentamiento, trabajo y enfriamiento
- **AND** cada fase tiene distancia o tiempo e intensidad cuando el contexto lo permita

#### Scenario: Propuesta de fuerza sin detalle

- **WHEN** la sugerencia es de fuerza
- **THEN** describe bloques y duración sin inventar ejercicios, series ni pesos
- **AND** lo indica explícitamente en la justificación

#### Scenario: Referencias del perfil

- **WHEN** el perfil tiene FC máxima, threshold pace o zonas
- **THEN** la propuesta puede referenciarlas
- **AND** no inventa valores ausentes

### Requirement: Estado de la sugerencia

La API SHALL persistir cada sugerencia con estado `pending`, `approved`, `dismissed`,
`failed` o `superseded`. Una nueva generación para la misma fecha SHALL marcar la
pendiente anterior como `superseded`. Aprobar o descartar exige estado `pending`.

#### Scenario: Regenerar

- **WHEN** se genera otra sugerencia para la misma fecha
- **THEN** la pendiente anterior queda `superseded`
- **AND** queda como máximo una sugerencia pendiente por fecha

#### Scenario: Decisión repetida

- **WHEN** se aprueba o descarta una sugerencia que ya no está pendiente
- **THEN** la API responde `409`
- **AND** no cambia la decisión guardada

#### Scenario: Descartar

- **WHEN** el usuario descarta una sugerencia pendiente
- **THEN** su estado pasa a `dismissed`
- **AND** no se crea ninguna sesión local

### Requirement: Aprobación como sesión local

Al aprobar una sugerencia pendiente, la API SHALL crear una sesión en
`scheduled_workouts` con `origin: "app"`, fecha, deporte, nombre, duración estimada y
estructura de la propuesta, y SHALL vincularla a la sugerencia. La operación SHALL ser
idempotente: una segunda aprobación NO SHALL duplicar la sesión. NO SHALL escribir en
COROS.

#### Scenario: Aprobar

- **WHEN** el usuario aprueba una sugerencia pendiente
- **THEN** la sugerencia pasa a `approved`
- **AND** se crea una sesión local con `origin: "app"`
- **AND** la sugerencia guarda el id de esa sesión
- **AND** no se escribe en COROS

#### Scenario: Aprobación repetida

- **WHEN** se intenta aprobar una sugerencia ya aprobada
- **THEN** la API responde `409`
- **AND** no se crea otra sesión local

#### Scenario: Sesión local visible

- **WHEN** la aprobación crea la sesión local
- **THEN** el próximo workout de Inicio la muestra
- **AND** se distingue de una sesión de COROS

### Requirement: Consulta de la sugerencia

La API SHALL exponer la sugerencia más reciente por fecha y la pendiente de una fecha
objetivo. Una fecha sin sugerencias SHALL devolver una lista o valor nulo sin fallar.

#### Scenario: Última sugerencia

- **WHEN** se consulta la fecha objetivo
- **THEN** se devuelve la sugerencia más reciente con su estado

#### Scenario: Sin sugerencias

- **WHEN** no existe una sugerencia para la fecha
- **THEN** la API responde `200`
- **AND** indica que no hay sugerencia

### Requirement: Contexto explícito en la propuesta

La justificación de la sugerencia SHALL mencionar la carga reciente, los días
disponibles, la duración máxima y la ausencia de sesión planificada cuando esos datos
existan. Los datos ausentes NO SHALL inventarse ni presentarse como medidos.

#### Scenario: Contexto completo

- **WHEN** existen carga, preferencias y calendario
- **THEN** la justificación explica por qué propone ese deporte y esa duración

#### Scenario: Contexto parcial

- **WHEN** faltan preferencias o carga
- **THEN** la sugerencia lo indica y usa un criterio conservador
- **AND** no inventa datos de salud
