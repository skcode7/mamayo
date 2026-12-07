# Design

## Context

Ver `proposal.md`. Hoy `+layout.svelte` registra `/sw.js` manualmente sin comprobar
actualizaciones ni avisar. El service worker generado llama `skipWaiting()`, así que un
build nuevo puede activarse mientras la página abierta sigue usando los activos viejos;
el usuario solo lo nota al recargar, como pasó con el detalle de Gravel.

El dashboard también muestra dos acciones flotantes (`FloatingActions.svelte`) que solo
abren “Próximamente”. Para una 1.0 que se probará varios días, ambas cosas generan
desconfianza y ruido.

P1 queda abierto a las notas del usuario. No se detalla todavía para no inventar
requisitos; se agregará a este change antes de implementarlo.

## Goals / Non-Goals

**Goals:**

- Avisar de una versión nueva y permitir actualizar sin dejar activos viejos.
- Quitar los CTA flotantes que no hacen nada.
- Mantener el cambio pequeño, incremental y verificable.

**Non-Goals:**

- Implementar audio, planificación con IA, alta manual de actividades o cumplimiento
  de planes.
- Cambiar la API, la base de datos o el modelo de autenticación.
- Resolver P1 antes de tener las notas concretas del usuario.

## Decisions

### 1. Aviso de actualización basado en `controllerchange`

Se registra el service worker con `updateViaCache: 'none'` y se llama
`registration.update()` al abrir la app, al volver a ella (`visibilitychange`/`focus`) y
en un intervalo moderado mientras la pestaña está activa. Se guarda si ya existía un
controller antes del registro para no mostrar el aviso en la primera instalación.

Cuando el nuevo service worker toma el control (`controllerchange` con controller
previo), o cuando `registration.waiting` existe, se muestra un banner fijo no modal:

- Texto: “Nueva versión disponible”.
- Acción: **Actualizar**.
- `role="status"` y `aria-live="polite"`.

Al activar **Actualizar** se recarga la página (`window.location.reload()`). No se
recarga automáticamente para no interrumpir formularios o notas a medio escribir. Si el
navegador mantiene el worker en espera, además se envía `SKIP_WAITING` como respaldo.

Alternativa descartada: recarga automática en `controllerchange`. Es más simple, pero
puede perder texto en un diálogo abierto. Para una app personal el aviso explícito es
suficiente y más seguro.

### 2. Banner en el layout, no en cada página

El estado y el banner viven en `+layout.svelte` para cubrir cualquier ruta. Es un
componente pequeño (`PwaUpdateBanner.svelte`) con una sola acción; no se agrega una
dependencia ni un store global. El layout ya es el lugar donde se registra el service
worker.

### 3. Quitar `FloatingActions`

Se elimina el componente y su uso en el dashboard. Las acciones de notas y planificación
volverán cuando exista una función real; hasta entonces no deben competir con el menú de
usuario ni con los accesos del dashboard. Se actualiza `docs/web.md` y el requisito
correspondiente.

### 4. P1 se detalla después

El proposal deja P1 como fase abierta. Cuando el usuario comparta sus notas, se
actualizan proposal/specs/tasks con requisitos verificables. No se implementa nada de P1
antes de ese detalle.

## Risks / Trade-offs

- **Navegadores que no disparan `controllerchange` hasta cerrar pestañas** → se consulta
  `registration.waiting` y se reintenta `update()` al volver a la app; el banner cubre el
  caso normal de Chrome/Android.
- **Aviso repetido en cada navegación** → se guarda un flag de sesión y solo se muestra
  cuando hay un build nuevo pendiente.
- **Prueba de actualización difícil en local** → se verifica con dos builds/preview y,
  si es posible, con la PWA instalada en Android; se documenta el procedimiento.
- **Banner sobre contenido** → se usa una franja inferior con padding y se prueba en
  360 px/escritorio; no bloquea el scroll.
- **P1 puede cambiar el alcance** → se mantiene el change activo y se actualiza antes de
  implementar, sin tocar P0.

## Migration Plan

1. Implementar el aviso y quitar los CTA flotantes.
2. Verificar `pnpm check`, `pnpm build` y el dashboard en 360 px/escritorio.
3. Probar dos builds para confirmar que el aviso aparece y actualiza.
4. Desplegar solo la PWA; no hay migración de base ni cambios de API.
5. Usar la app unos días; luego detallar P1 con las notas del usuario.

## Open Questions

Ninguna para P0. P1 queda pendiente de las notas del usuario, por decisión explícita.
