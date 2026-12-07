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

### 4. Inicio compacto con periodo fijo de 10 días

Se elimina el selector 7/28/90 y la pantalla se llama **Inicio**. El resumen se pide con
`days=10`; de ahí salen el ritmo promedio y el sueño promedio. El objetivo semanal y el
próximo workout ya usan su propia lógica. Se quitan las tarjetas de actividades,
distancia, duración, HRV y running, y las secciones de actividades/competencias
recientes. El texto “Actualizado…” queda justo antes del footer.

### 5. Última actividad reutiliza el modal por ruta

La tarjeta **Última Actividad** navega a `/activities?analysis=<id>` y el listado abre
su modal de análisis existente. Es reutilización real sin mover ahora cientos de líneas
a un componente compartido. Si más adelante se quiere el modal sobre Inicio, se extrae
el componente; para 1.0 prima el cambio pequeño. **Ver todas** navega a `/activities`.

### 6. Semana local del perfil

`WeeklyGoalService` y `DashboardService` usan la fecha local del perfil
(`local_date(profile.timezone, utcnow())`) en vez de `utcnow().date()`. Así un domingo a
las 20:07 en Ecuador sigue en la semana que termina ese domingo, aunque en UTC ya sea
lunes.

### 7. Ajustes de IA más simples

Se deja una sola acción **Agregar modelo** en la cabecera; se quitan los botones por
grupo. El formulario conserva el selector de tipo de uso. Se agrega `high` al
razonamiento. El `<dialog>` se centra explícitamente con `m-auto` y dimensiones
acotadas. La consulta al catálogo de OpenRouter para recomendar modelos queda para un
plan posterior.

### 8. Novedades paginadas

La vista de Novedades muestra cinco versiones por página con **Anterior/Siguiente** y
un contador de página. Es paginación en cliente porque el JSON ya está en el bundle.

### 9. Controles del análisis

En el modal de análisis, **Cerrar** y **Generar/Regenerar análisis** pasan a una fila
fija al final. Se elimina el encabezado “Último análisis”. El detalle por minuto se
formatea con `Date`/`toLocaleTimeString` para usar la zona horaria del navegador. La
retroalimentación general se guarda en `onblur`, con el mismo patrón que las notas por
segmento; se quita su botón de guardado.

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
- **Reutilizar el modal por ruta** → el usuario ve la lista de actividades detrás; se
  documenta y se puede extraer el componente si la fricción aparece en las pruebas.
- **Zona horaria del navegador** → el detalle por minuto usa la hora del dispositivo, que
  coincide con la del perfil en el caso normal; si se viaja, el usuario ve su hora local.
- **Paginación de novedades** → el JSON ya está en el bundle; no hay llamadas ni estado
  de servidor que sincronizar.
- **Catálogo de OpenRouter** → queda fuera de P1 para no mezclar una integración externa
  con la estabilización.

## Migration Plan

1. P0: aviso de actualización y retiro de los CTA flotantes.
2. P1: Inicio compacto, fecha local, ajustes de IA, paginación de Novedades y controles
   del análisis.
3. Verificar `uv run pytest`, `pnpm check`, `pnpm build` y las pantallas en 360
   px/escritorio.
4. Desplegar API y PWA juntas para que la fecha local y la UI viajen en el mismo release.
5. Usar la app unos días y recoger fricción antes de cerrar 1.0.

## Open Questions

Ninguna para P1. El catálogo de OpenRouter para recomendar modelos queda como plan
posterior, fuera de este change.
