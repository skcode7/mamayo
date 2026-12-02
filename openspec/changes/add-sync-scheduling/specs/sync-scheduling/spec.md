# Spec Delta

## Purpose

Permitir que la sincronización con COROS se ejecute automáticamente según reglas
configurables, con un worker en cola y estado observable, sin duplicar ejecuciones.

## ADDED Requirements

### Requirement: Reglas de sincronización configurables

La API SHALL permitir listar, crear, editar y eliminar reglas de sincronización con
días, hora local, estado y zona horaria. La migración SHALL sembrar lunes a viernes a
las 06:00 y 11:00, y sábado/domingo cada hora de 08:00 a 11:00.

#### Scenario: Regla de semana

- **WHEN** se crea una regla para lunes a viernes a las 06:00
- **THEN** se guarda con días laborables, hora y zona horaria de Ecuador
- **AND** aparece en la lista de configuración

#### Scenario: Regla de fin de semana

- **WHEN** se crea una regla para sábado y domingo cada hora entre 08:00 y 11:00
- **THEN** se guardan las cuatro ocurrencias o una regla por hora
- **AND** el worker las evalúa en hora local

#### Scenario: Regla inválida

- **WHEN** la hora no es válida o los días están vacíos
- **THEN** la API responde `422`
- **AND** no guarda la regla

#### Scenario: Desactivar regla

- **WHEN** se desactiva una regla
- **THEN** deja de generar ejecuciones
- **AND** conserva su historial

### Requirement: Evaluación de ventanas e idempotencia

El worker SHALL evaluar las reglas cada cinco minutos en `America/Guayaquil` y
SHALL crear como máximo una ejecución por regla y horario. Una ejecución ya
registrada no SHALL volver a encolarse.

#### Scenario: Ventana vencida

- **WHEN** la hora local coincide con una regla activa
- **THEN** se crea una ocurrencia y se encola la sincronización
- **AND** se registra el horario programado

#### Scenario: Tick repetido

- **WHEN** el evaluador corre dos veces en la misma ventana
- **THEN** la segunda ejecución no crea otra ocurrencia
- **AND** no encola un duplicado

#### Scenario: Regla desactivada

- **WHEN** una regla está desactivada
- **THEN** el evaluador la ignora

### Requirement: Sincronización completa

Cada ejecución automática SHALL sincronizar actividades con FIT y detalle, salud y
planes/calendario. Si un ámbito falla, SHALL registrar el error y continuar con los
demás. El resultado SHALL quedar en `sync_runs` por ámbito.

#### Scenario: Sincronización completa correcta

- **WHEN** se ejecuta una sincronización automática
- **THEN** se importan actividades, salud y planes
- **AND** el próximo workout refleja el estado actualizado

#### Scenario: Falla de un ámbito

- **WHEN** salud falla pero actividades y planes funcionan
- **THEN** actividades y planes se guardan
- **AND** el fallo de salud queda registrado

#### Scenario: COROS no conectado

- **WHEN** COROS no está conectado
- **THEN** la ejecución falla con un mensaje claro
- **AND** no se reintenta indefinidamente

### Requirement: Exclusión mutua y reintentos

El sistema SHALL evitar dos sincronizaciones simultáneas. El worker SHALL reintentar
fallos transitorios y SHALL registrar el resultado final. Una sincronización manual
SHALL respetar la misma exclusión.

#### Scenario: Sincronización en curso

- **WHEN** ya hay una sincronización ejecutándose
- **THEN** la nueva ejecución espera o se omite con aviso
- **AND** no se solapan escrituras

#### Scenario: Fallo transitorio

- **WHEN** el MCP falla de forma transitoria
- **THEN** el worker reintenta según la política configurada
- **AND** el estado final queda registrado

### Requirement: Configuración y estado por API

La API SHALL exponer la lista de reglas, su edición y el estado de las últimas
sincronizaciones. También SHALL permitir disparar una sincronización manual completa.

#### Scenario: Listar reglas

- **WHEN** se consulta la configuración
- **THEN** se devuelven reglas, estado y última ejecución

#### Scenario: Sincronización manual

- **WHEN** el usuario solicita sincronizar ahora
- **THEN** se ejecuta o encola la sincronización completa
- **AND** se devuelve el estado resultante

### Requirement: Worker y zona horaria

La aplicación SHALL ejecutar el worker en un proceso separado con la misma imagen de
la API. Las reglas SHALL interpretarse en `America/Guayaquil` y persistirse en UTC.

#### Scenario: Reinicio de la API

- **WHEN** la API se reinicia
- **THEN** el worker continúa procesando la cola
- **AND** las reglas no se pierden

#### Scenario: Cambio de hora local

- **WHEN** cambia la hora de una regla
- **THEN** la siguiente evaluación usa la nueva hora
- **AND** no ejecuta la hora anterior
