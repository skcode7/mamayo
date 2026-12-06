# ai Specification

## Purpose
Configurar proveedores y modelos de IA por tipo de uso y generar texto con una interfaz propia que permita cambiar de proveedor sin tocar el dominio.

## Requirements

### Requirement: Configuración de modelos de IA

La API SHALL persistir configuraciones con proveedor, modelo, tipo de uso, URL base,
estado, marca de default y configuración extra. SHALL existir como máximo un default
por tipo de uso. La clave de API no SHALL guardarse en la base.

#### Scenario: Modelo sembrado

- **WHEN** se aplica la migración
- **THEN** existe un modelo de texto de OpenRouter habilitado como default
- **AND** su clave se toma de `OPENROUTER_API_KEY`

#### Scenario: Cambiar default

- **WHEN** se marca otra configuración como default del mismo tipo
- **THEN** la anterior deja de ser default

#### Scenario: Consultar modelos

- **WHEN** se consulta `GET /ai/models?use_type=text`
- **THEN** la API devuelve las configuraciones de texto
- **AND** no expone claves ni secretos

### Requirement: Generación de texto con proveedor intercambiable
El dominio SHALL depender de una interfaz de generación de texto, no del formato de un
proveedor. El adaptador inicial SHALL ser OpenRouter con timeout y errores
controlados. Un proveedor desconocido o sin clave SHALL producir un error explícito.

#### Scenario: OpenRouter disponible

- **WHEN** existe una configuración de texto habilitada y la clave está definida
- **THEN** el adaptador envía el prompt a OpenRouter
- **AND** devuelve el texto y el uso de tokens

#### Scenario: Proveedor desconocido

- **WHEN** la configuración apunta a un proveedor no soportado
- **THEN** la generación falla con un error explícito
- **AND** no se inventa una respuesta

#### Scenario: Error del proveedor

- **WHEN** OpenRouter responde con error o timeout
- **THEN** la API devuelve un error controlado
- **AND** no expone la clave ni el cuerpo sensible

### Requirement: Ajuste de instrucciones por modelo

La configuración SHALL incluir un `prompt_append` opcional. El servicio SHALL
agregarlo al system prompt antes de llamar al proveedor, sin reemplazar las reglas
base de idioma, brevedad y ausencia de diagnóstico médico.

#### Scenario: Ajuste configurado

- **WHEN** el modelo tiene `prompt_append`
- **THEN** el system prompt incluye ese texto
- **AND** conserva las reglas base del análisis

#### Scenario: Sin ajuste

- **WHEN** `prompt_append` es nulo o vacío
- **THEN** se usa solo el system prompt base

### Requirement: Razonamiento configurable por proceso

`use_type` SHALL identificar el proceso de la app (`activity_analysis`,
`plan_generation`, `history_analysis`, `capture_interpretation`, etc.), no una
modalidad. Los `settings` SHALL poder incluir `reasoning`. El adaptador SHALL
reenviarlo al proveedor. El modelo default de `activity_analysis` SHALL usar
razonamiento desactivado.

#### Scenario: Análisis sin razonamiento

- **WHEN** se genera un análisis de actividad
- **THEN** el proveedor recibe `reasoning.effort = none`
- **AND** la respuesta visible no depende de tokens de razonamiento

#### Scenario: Proceso con razonamiento

- **WHEN** un proceso futuro configura `reasoning.effort` distinto de `none`
- **THEN** el adaptador reenvía esa configuración
- **AND** puede usar un modelo o default propio

### Requirement: Eliminación de configuración de IA

La API SHALL permitir eliminar una configuración de IA por su id. Si la configuración
no existe, SHALL responder `404`. Si era default, el tipo de uso SHALL quedar sin
default hasta que se configure otro. La operación NO SHALL exponer claves ni secretos.

#### Scenario: Eliminar modelo

- **WHEN** se elimina una configuración existente
- **THEN** la API responde sin contenido
- **AND** la configuración deja de aparecer en el listado

#### Scenario: Modelo inexistente

- **WHEN** se intenta eliminar un id que no existe
- **THEN** la API responde `404`

#### Scenario: Default eliminado

- **WHEN** se elimina el default de un `use_type`
- **THEN** ese tipo de uso queda sin default
- **AND** los procesos que lo requieran fallan con un error controlado

### Requirement: Proceso de generación de workouts

La API SHALL reconocer `workout_generation` como `use_type`. Su default SHALL poder
usar `reasoning.effort` `low` o `medium` y SHALL ser independiente del modelo de
`activity_analysis`.

#### Scenario: Modelo propio

- **WHEN** existe un default habilitado de `workout_generation`
- **THEN** el proceso puede resolverlo sin usar el default de `activity_analysis`
- **AND** conserva su propio `prompt_append`

#### Scenario: Sin default

- **WHEN** no existe default de `workout_generation`
- **THEN** el proceso responde que falta configuración
- **AND** no reutiliza silenciosamente otro tipo de uso

#### Scenario: Razonamiento configurado

- **WHEN** el default define `reasoning.effort` `low` o `medium`
- **THEN** el adaptador reenvía esa configuración al proveedor
