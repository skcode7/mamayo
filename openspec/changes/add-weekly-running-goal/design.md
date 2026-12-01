# Design

## Context

El dashboard ya entrega agregados y la PWA tiene un home mobile-first. No existe
perfil ni modelo de objetivos. La meta semanal de running puede existir de forma
independiente y enlazarse al perfil más adelante. Ver `proposal.md` y las delta
specs.

## Goals / Non-Goals

**Goals:**

- Persistir un objetivo semanal en metros con historial por semana efectiva.
- Calcular la semana actual y anterior lunes–domingo con actividades de running.
- Exponer el objetivo en la API y en el home, con edición simple.

**Non-Goals:**

- Perfil completo, peso, mediciones o zonas de entrenamiento.
- Objetivos por disciplina distintos de running.
- Objetivos anuales, de competencia o múltiples metas simultáneas.
- Notificaciones, IA o recomendaciones automáticas.

## Decisions

### Modelo `weekly_running_goal`

Tabla `weekly_running_goal` con `id`, `effective_from` (lunes de la semana),
`target_distance_meters`, `created_at` y `updated_at`. `effective_from` es único. Un
`PUT` en la semana actual actualiza la fila de esa semana; en una semana nueva crea
otra. El objetivo vigente es la fila con `effective_from` más reciente menor o igual
a la fecha actual. Así se conserva el historial sin una tabla de versiones separada.

El objetivo es independiente del perfil porque ese módulo todavía no existe. Cuando
se agregue, el perfil podrá aportar zona horaria y preferencias de disciplina.

### Semana lunes–domingo en UTC

La semana actual empieza el lunes a las 00:00 UTC y termina el domingo a las 23:59:59
UTC; la anterior es la semana previa. Se usa UTC para coincidir con
`Activity.started_at` y `GET /dashboard/summary`. La zona horaria local queda como
mejora cuando exista perfil. Las actividades se filtran por `started_at` y por los
códigos de running 100–105.

### API

- `GET /goals/weekly-running`: objetivo vigente, semana actual y semana anterior.
- `PUT /goals/weekly-running`: cuerpo `{ "target_distance_meters": 40000 }`;
  responde el mismo contrato. Valida `1..1_000_000` metros.
- `GET /dashboard/summary` agrega `weekly_goal` con el mismo contrato.

El servicio de objetivos calcula las distancias y el dashboard lo reutiliza para no
duplicar la lógica. No hay endpoint de historial en esta iteración; la tabla lo
conserva para consultas futuras.

### Home

El widget va arriba de las dos grillas de tarjetas y muestra:

- Objetivo y acumulado, con barra de progreso y porcentaje.
- Resultado de la semana anterior.
- Acción “Definir objetivo” o “Editar objetivo” que abre un formulario modal con
  kilómetros. La web convierte a metros antes del `PUT`.

Si no hay objetivo, el widget muestra “Sin objetivo semanal” y la acción para
definirlo. El resultado de la semana anterior se muestra igual. El formulario valida
un número mayor que cero y muestra el error sin enviar la petición.

### Verificación

Tests de repositorio y servicio para límites de semana, running, historial y sin
objetivo. Tests de router para GET/PUT y validación. Test del resumen con
`weekly_goal`. Playwright para el widget, edición y mobile-first. `pnpm check` y
`pnpm build` para la web.

## Risks / Trade-offs

- **Semana en UTC** → puede diferir de la semana local cerca de medianoche; se
  documenta y se resuelve con zona horaria del perfil más adelante.
- **Cambio de objetivo a mitad de semana** → actualiza la fila de esa semana y
  recalcula el porcentaje; no reescribe semanas anteriores.
- **Sin opción de borrar el objetivo** → se puede cambiar por otro; borrar queda para
  un cambio posterior si hace falta.
- **Historial sin endpoint** → la tabla lo conserva; se expone cuando haya una
  pantalla de objetivos.

## Migration Plan

1. Crear `weekly_running_goal` con `effective_from` único.
2. Desplegar API y web.
3. Rollback: eliminar la tabla; el dashboard vuelve a no tener `weekly_goal` y la web
   muestra el estado sin objetivo.

## Open Questions

Ninguna.
