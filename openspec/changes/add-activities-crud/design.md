# Design

## Context

La API solo lista actividades y expone la URL del FIT. La sincronización actual
sobrescribe todos los campos de una actividad existente. El listado web es de solo
lectura. Ver `proposal.md` y las delta specs.

## Goals / Non-Goals

**Goals:**

- Editar datos normalizados de actividades migradas sin que el próximo sync los pise.
- Ocultar actividades eliminadas de forma lógica y estable frente al sync.
- Ofrecer acciones de edición y eliminación en el listado interno.

**Non-Goals:**

- Crear actividades manuales o externas (queda para otro cambio).
- Restaurar actividades eliminadas desde la UI.
- Editar `external_id`, `sport_type`, payload crudo, FIT o notas.
- Notas, IA o cambios en el dashboard.

## Decisions

### Columnas `manual_override` y `deleted_at`

Se agregan a `activities`: `manual_override` booleano con `false` por defecto y
`deleted_at` datetime nullable. Una edición marca `manual_override=true`; un borrado
marca `deleted_at`. No se borra la fila ni el FIT.

### Sincronización respetuosa

`ActivityRepository.upsert` conserva la fila sin tocar campos si `manual_override` es
verdadero o `deleted_at` no es nulo. La sincronización sigue registrando la ejecución
y el payload crudo, pero no revive ni sobrescribe la actividad. El costo es que una
actividad editada deja de recibir cambios de COROS; se documenta y se puede revertir
manualmente en el futuro.

### Edición

`PATCH /activities/{id}` acepta solo campos normalizados editables: nombre de deporte,
ubicación, inicio, fin, duración, distancia, FC media, calorías y series. El schema
prohíbe campos extra (`extra="forbid"`), por lo que `external_id` y `sport_type`
responden `422`. Si cambian distancia y duración, se recalcula el ritmo. La respuesta
es la actividad normalizada.

### Borrado lógico y listados

`DELETE /activities/{id}` marca `deleted_at` y responde `204`. `GET /activities` y
`GET /activities/{id}` filtran `deleted_at is null`; el FIT de una actividad eliminada
también responde `404`. Una segunda eliminación responde `404`.

### UI

En `/activities`, cada fila/card agrega acciones de editar y eliminar junto a las de
notas/IA. Editar abre un diálogo con los campos permitidos; eliminar abre una
confirmación con el nombre de la actividad. Después de guardar o eliminar se vuelve a
cargar la primera página del listado (sin recargar el navegador). En móvil los iconos
tienen nombres accesibles y foco visible.

### Verificación

Tests de repositorio para override, tombstone y sync; tests de router para detalle,
edición, borrado y `422`; Playwright para editar, cancelar, eliminar y cancelar. Se
mantiene `pnpm check`, `pnpm build` y la prueba PWA.

## Risks / Trade-offs

- **Edición permanente frente a COROS** → `manual_override` protege el cambio; se
  documenta que el sync ya no actualiza esa actividad.
- **Borrado sin restauración** → la fila y el FIT se conservan; se puede agregar una
  restauración en otro cambio.
- **Listado resetea a la primera página** tras editar/eliminar → simple y predecible;
  si molesta, se puede preservar la posición después.
- **Fechas locales** → el formulario usa `datetime-local` y envía ISO; la API guarda
  UTC como el resto de actividades.

## Migration Plan

1. Agregar `manual_override` y `deleted_at` a `activities`.
2. Desplegar API y web.
3. Rollback: quitar las columnas; las actividades vuelven a ser todas visibles y el
   sync las sobrescribe.

## Open Questions

Ninguna.
