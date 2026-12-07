# Spec Delta

## ADDED Requirements

### Requirement: Controles del análisis

El diálogo de análisis SHALL agrupar **Cerrar** y **Generar/Regenerar análisis** en una
única fila al final. NO SHALL mostrar el encabezado “Último análisis”. El detalle por
minuto SHALL mostrarse en la zona horaria local del navegador. La retroalimentación
general SHALL guardarse al perder el foco, sin un botón de guardado.

#### Scenario: Acciones al final

- **WHEN** el usuario abre el análisis
- **THEN** **Cerrar** y **Generar/Regenerar análisis** están en una fila al final
- **AND** el encabezado “Último análisis” no aparece

#### Scenario: Hora local

- **WHEN** se muestra el detalle por minuto
- **THEN** las horas se convierten de UTC a la hora local del navegador

#### Scenario: Guardar al salir

- **WHEN** el usuario edita la retroalimentación general y sale del campo
- **THEN** la app la guarda sin pedir un botón
- **AND** muestra el estado de guardado
