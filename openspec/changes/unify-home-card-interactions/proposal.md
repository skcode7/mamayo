# Proposal

## Why

En Inicio, algunas tarjetas activan su contenido al tocarla y otras dependen de un
botón o indicador visual, lo que vuelve inconsistente la interacción. Además, la ruta
de seguimiento usa “Volver” mientras las demás vistas dicen “Volver a inicio”.

## What Changes

- Hacer que la tarjeta de última actividad abra su diálogo al activar el área principal
  completa; conservar **Ver todas** como acceso independiente al historial.
- Mantener la tarjeta **Seguimiento de sesiones** como enlace de tarjeta completa y
  retirar su indicador de flecha, sin cambiar su destino ni el acceso a COROS del
  próximo workout.
- Hacer que la tarjeta de sugerencia genere desde su superficie cuando aún no hay
  propuesta; conservar los controles explícitos de aprobar, descartar y regenerar cuando
  ya existe una sugerencia.
- Unificar como **Volver a inicio** el texto de navegación de regreso en las vistas
  internas.

## Capabilities

### New Capabilities

- `web-navigation`: texto y comportamiento consistentes de regreso a Inicio en las
  vistas internas de la PWA.

### Modified Capabilities

- `web-dashboard`: activación directa de las tarjetas de última actividad, seguimiento
  de sesiones y sugerencia, conservando sus destinos y acciones secundarias distintas.

## Impact

- Componentes `LastActivityCard` y `WorkoutSuggestionCard`, el acceso a seguimiento en
  Inicio y los encabezados internos de navegación.
- Documentación de la PWA y verificaciones visuales de teclado, móvil a 360 px y
  escritorio.
- Sin cambios de API ni dependencias.
