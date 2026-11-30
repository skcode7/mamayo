# Spec Delta

## ADDED Requirements

### Requirement: Cliente MCP autenticado

La API SHALL obtener un `access_token` válido mediante `CorosTokenManager` y SHALL usarlo para llamar al MCP de COROS. El cliente SHALL invocar `querySportRecords` y SHALL conservar la respuesta cruda de la herramienta.

#### Scenario: Token vigente

- **WHEN** existe una conexión válida y se solicita una sincronización
- **THEN** la API llama al MCP con el token almacenado
- **AND** no usa tokens de la sonda ni variables de entorno

#### Scenario: Token vencido

- **WHEN** el token está por vencer
- **THEN** la API lo renueva antes de llamar al MCP
- **AND** persiste la rotación del `refresh_token`

### Requirement: Sincronización manual

La API SHALL exponer una operación de sincronización bajo demanda que acepte un rango de días entre 1 y 90. La sincronización SHALL registrar una ejecución con estado, fecha, cantidad de registros encontrados, creados y actualizados. No SHALL ejecutarse automáticamente en segundo plano.

#### Scenario: Sincronización exitosa

- **WHEN** el usuario solicita sincronizar los últimos 7 días
- **THEN** la API consulta COROS, importa las actividades y devuelve el resumen
- **AND** registra la ejecución como completada

#### Scenario: Rango inválido

- **WHEN** se solicita un rango menor a 1 o mayor a 90 días
- **THEN** la API rechaza la solicitud sin llamar a COROS

### Requirement: Parseo de actividades

La API SHALL convertir la respuesta de texto de `querySportRecords` en registros con fecha, disciplina, duración, distancia, ritmo, frecuencia cardíaca, calorías, series y ubicación cuando estén presentes. Los campos ausentes SHALL quedar nulos y un registro malformado no SHALL abortar el resto de la sincronización.

#### Scenario: Running y fuerza

- **WHEN** la respuesta incluye actividades de running y fuerza
- **THEN** ambas se normalizan con sus campos disponibles
- **AND** una actividad de fuerza sin distancia conserva distancia nula

#### Scenario: Registro malformado

- **WHEN** un bloque no respeta el formato esperado
- **THEN** la API lo omite, incrementa el contador de omitidos y continúa con los demás

### Requirement: Errores de sincronización

La API SHALL responder con conflicto si COROS no está conectado, SHALL registrar el error si el MCP falla y SHALL evitar filtrar tokens en la respuesta. Un reintento SHALL ser seguro y no duplicar actividades.

#### Scenario: Sin conexión

- **WHEN** se solicita sincronizar sin una conexión de COROS
- **THEN** la API responde `409` con un mensaje accionable

#### Scenario: Falla del MCP

- **WHEN** la llamada al MCP devuelve un error
- **THEN** la ejecución queda registrada como fallida
- **AND** la respuesta no incluye tokens ni el cuerpo crudo

### Requirement: Descarga de FIT en la sincronización

La API SHALL solicitar a COROS las URLs de descarga de los FIT de las actividades sincronizadas y SHALL entregarlas a la capa de archivos. Un error de cuota o de descarga no SHALL abortar la importación de actividades.

#### Scenario: URLs obtenidas

- **WHEN** la sincronización de actividades termina
- **THEN** la API solicita las URLs de FIT de las actividades del rango
- **AND** pasa cada URL a la capa de almacenamiento

#### Scenario: Cuota agotada

- **WHEN** COROS informa que se alcanzó la cuota diaria
- **THEN** la API registra la advertencia
- **AND** conserva las actividades ya importadas
