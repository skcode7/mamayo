# Design

## Context

Ver `proposal.md` para la motivación y `specs/` para el comportamiento requerido.
Actualmente, Última actividad usa un botón en el cuerpo de la tarjeta y un enlace
secundario **Ver todas**; Seguimiento de sesiones es un enlace de tarjeta completa con
un indicador decorativo de flecha; y la tarjeta de sugerencia tiene un botón de
generación separado cuando aún no existe propuesta. Solo `/training-schedule` muestra
“Volver” en vez de “Volver a inicio”.

## Goals / Non-Goals

**Goals:**

- Usar controles HTML nativos para las superficies accionables y mantener el acceso
  con teclado, foco visible y estados deshabilitados durante operaciones.
- Evitar controles interactivos anidados; preservar **Ver todas** y los controles de
  decisión de una sugerencia existente como acciones distintas.
- Mantener intactos los destinos de las tarjetas y el acceso a COROS.

**Non-Goals:**

- Cambiar la navegación externa a COROS o eliminar enlaces secundarios con propósitos
  distintos.
- Hacer que una tarjeta con una sugerencia pendiente apruebe o descarte al tocar su
  superficie; esas decisiones continúan en controles explícitos.
- Cambiar contratos de API, datos persistidos, dependencias o estructura global de
  componentes.

## Decisions

### Usar un control primario semántico por estado

En Última actividad, la acción principal seguirá siendo un botón nativo para abrir el
diálogo. El enlace **Ver todas** permanecerá independiente y fuera de ese botón; se
retirará el texto “Ver análisis →” que aparenta ser un segundo CTA. La tarjeta naranja
seguirá siendo un enlace nativo de tarjeta completa y se quitará la flecha decorativa.

En Sugerencia de workout, el estado sin propuesta usará la superficie de la tarjeta
como botón primario de generación. Los estados de carga y error conservarán su
comportamiento actual. Cuando exista una propuesta, la tarjeta continuará como
contenedor con controles separados de **Aprobar**, **Descartar** y **Regenerar**; no se
convertirá todo el contenedor en botón porque tiene varias acciones mutuamente
distintas y el detalle incluye un disclosure.

Se descarta convertir el artículo completo de cada tarjeta en un `button`: causaría
controles interactivos anidados en Última actividad y en la propuesta existente, y
haría ambiguo el propósito del tap.

### Uniformar el enlace de regreso sin agregar un componente global

Se conservará la estructura actual de encabezados. Se actualizará el texto de la ruta
de seguimiento a **← Volver a inicio**, igual que en las otras vistas internas; no se
creará una abstracción compartida para un único cambio de texto.

### Validación del cambio

Verificar navegación y acciones por mouse/touch y teclado, estados de generación y
decisión, foco visible y composición en 360 px y escritorio. Correr `pnpm check` y
`pnpm build` desde `apps/web`.

## Risks / Trade-offs

- **Al retirar el botón visible de generación, la acción podría parecer menos obvia** →
  conservar el estilo de superficie interactiva, cursor, estados hover/active y un foco
  visible claro; el texto de la tarjeta seguirá indicando que puede generar.
- **Un cambio de área clicable podría interceptar acciones secundarias** → mantener
  enlaces y botones como hermanos semánticos, nunca anidados en el control principal.
- **La tarjeta pendiente conserva más de una acción** → su superficie no ejecutará
  generación; cada decisión seguirá en su propio botón con etiqueta explícita.

## Migration Plan

No hay migración de datos ni despliegue de API. Actualizar los componentes y los textos
de navegación, documentar la convención y validar el build estático antes de entregar.
