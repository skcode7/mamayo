# Spec Delta

## MODIFIED Requirements

### Requirement: Errores de sincronización

La API SHALL responder `409` con un mensaje accionable si COROS no está conectado, `502` si el MCP falla y `500` ante un error inesperado. Cada fallo SHALL clasificarse con un código estable y un mensaje seguro. Las respuestas SHALL excluir tokens, cuerpos crudos y stack traces; el detalle técnico SHALL registrarse solo del lado del servidor. Un fallo de S3 o de FIT no SHALL convertir la sincronización de actividades en un error. Un reintento SHALL ser seguro y no duplicar actividades.

#### Scenario: Sin conexión

- **WHEN** se solicita sincronizar sin una conexión de COROS
- **THEN** la API responde `409` con el código `coros_not_connected`
- **AND** el mensaje indica que hay que volver a conectar COROS

#### Scenario: Falla del MCP

- **WHEN** la llamada al MCP devuelve un error
- **THEN** la ejecución queda registrada como fallida
- **AND** la API responde `502` con el código `coros_unavailable`
- **AND** la respuesta no incluye tokens ni el cuerpo crudo

#### Scenario: Error inesperado

- **WHEN** la sincronización falla por una causa no clasificada
- **THEN** la API responde `500` con el código `sync_failed`
- **AND** el mensaje es genérico y no expone la excepción interna

#### Scenario: Fallo de S3 durante el FIT

- **WHEN** la configuración o la conexión con S3 falla durante la sincronización
- **THEN** la sincronización de actividades termina correctamente
- **AND** la respuesta incluye una advertencia sobre el FIT omitido
- **AND** no se devuelve un error de COROS
