# Design

## Context

Ver `proposal.md` para la motivación. La lista `/activities` ya consume
`GET /activities` con paginación de servidor y el contrato generado en
`apps/web/src/lib/api/schema.d.ts` ya incluye `POST /integrations/coros/sync` con
respuesta `SyncRead`. El dashboard tiene un botón “Actualizar” que solo ejecuta
`load()` contra la API local.

## Goals / Non-Goals

**Goals:**

- Dar una acción explícita para traer actividades nuevas desde COROS.
- Mostrar resultado y errores sin perder el listado.
- Mantener el flujo simple, sin worker ni estado global.

**Non-Goals:**

- Sincronizar salud o planes desde la UI.
- Sincronización automática o en segundo plano.
- Reintentos automáticos, progreso por actividad o cancelación.
- Cambios en la API o en el contrato.

## Decisions

### Componente `SyncButton`

Se crea `apps/web/src/lib/components/SyncButton.svelte` con las props `days`,
`includeFit`, `onstart`, `onsynced` y `onerror`. El componente solo controla el botón
y su estado `syncing`; la página conserva el mensaje visible.

Alternativa considerada: implementar todo dentro de `/activities`. Se descarta para
poder reutilizarlo cuando se agregue la sincronización de salud o planes.

### Función `syncActivities` en el cliente

Se agrega a `client.ts` una función tipada que llama al endpoint con `days=7` e
`include_fit=true`. Extrae `detail` de la respuesta de error de FastAPI para mostrar
“COROS no está conectado” o el mensaje del MCP en lugar de un texto genérico.

### Estado y recarga

La página usa un aviso separado del error de carga del listado:

- Éxito: “2 nuevas, 3 actualizadas; 2 FIT descargados”.
- Sin novedades: “Sin actividades nuevas; 5 actualizadas”.
- Aviso: agrega el primer `warning` y la cantidad restante.
- Error: muestra el mensaje de la API y conserva las filas.

Al terminar con éxito se llama `loadPage(true)`, que reinicia `offset`, reemplaza la
lista y vuelve a la primera página. Es aceptable perder la posición de scroll porque
las actividades nuevas aparecen al inicio.

### Sin conexión

El componente revisa `navigator.onLine` antes de llamar a la API. Si no hay red, no
envía la petición y reporta “Sin conexión; no se puede sincronizar”. La página ya
tiene el aviso general de offline.

### Dashboard

Se quita el botón de recarga del encabezado. `selectDays` siempre llama a `load()`,
incluso cuando el periodo ya está activo, así que pulsar el periodo seleccionado
recarga el resumen. No se agrega sincronización al home.

### Ubicación y móvil

En `/activities`, la acción va a la derecha del encabezado, junto a “Volver”. El
encabezado ya es `flex-col` en móvil y `sm:flex-row` en escritorio. En 360 px el
título queda arriba y las acciones abajo, sin scroll horizontal. El botón incluye
foco visible, `aria-busy` mientras sincroniza y texto accesible.

## Risks / Trade-offs

- **La sincronización tarda varios segundos** → el botón se deshabilita y muestra
  “Sincronizando…”; no se permite duplicar la solicitud.
- **El endpoint descarga FIT y puede agotar la cuota** → los avisos de la API se
  muestran junto al resultado; la actividad principal igual se guarda.
- **Recargar la primera página pierde la posición** → se prioriza ver las actividades
  nuevas al inicio.
- **El listado puede quedar vacío si la API falla después del sync** → el error de
  sincronización se muestra aparte y las filas existentes se conservan.

## Migration Plan

Cambio solo de frontend. Se publica con el build de la PWA. Rollback: revertir los
componentes, restaurar el botón “Actualizar” anterior y devolver el retorno temprano
en `selectDays`; no hay datos ni migraciones que deshacer.
