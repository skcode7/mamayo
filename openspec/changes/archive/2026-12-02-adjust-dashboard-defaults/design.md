# Design

## Context

El dashboard usa `let days = $state(28)` y muestra dos tarjetas con el subtítulo
“Las últimas tres, aunque estén fuera del periodo”. El selector y los enlaces ya
funcionan.

## Goals / Non-Goals

**Goals:**

- Abrir con 7 días.
- Quitar el subtítulo redundante de las dos tarjetas.
- Mantener selector, listas y enlaces.

**Non-Goals:**

- Cambiar la API, la paginación o la cantidad de elementos.
- Cambiar el diseño de las tarjetas.
- Agregar preferencias persistentes.

## Decisions

- El periodo inicial pasa a `7`.
- Se elimina la prop `subtitle` de las dos secciones. El componente `Section` ya la
  trata como opcional.
- No se guarda la preferencia en almacenamiento; al recargar vuelve a 7 días.

## Risks / Trade-offs

- **Menos contexto inicial** → 7 días es el caso de uso diario; el selector permite
  ampliar.
- **Sin persistencia** → recargar vuelve a 7; es el comportamiento esperado.

## Migration Plan

Cambio solo de frontend. Rollback: volver a 28 y restaurar los subtítulos.
