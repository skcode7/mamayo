# Design

## Context

La API ya expone actividades, salud, planes y competencias con paginación. El
dashboard necesita una lectura agregada y estable para la PWA. Ver `proposal.md`.
Los datos existentes usan fechas UTC y las tablas de salud, agenda y competencias ya
tienen índices por fecha; actividades no tiene índice en `started_at`.

## Goals / Non-Goals

**Goals:**

- Un solo endpoint con un contrato estable para la pantalla principal.
- Agregados calculados en la base, sin traer historiales completos al proceso.
- Respuestas vacías y deterministas cuando todavía no hay datos.

**Non-Goals:**

- Métricas de carga (CTL, ATL, TRIMP, TSS) o zonas de FC.
- Perfil, peso, composición corporal o objetivos.
- Caché, materialización o tablas nuevas.
- Gráficos o frontend.

## Decisions

### Un endpoint agregado

`GET /dashboard/summary?days=28` devuelve todo el resumen en una respuesta. Se
prefiere a que el cliente combine `/activities`, `/health/daily`,
`/training-schedule` y `/competitions`, porque reduce viajes y centraliza las reglas
de cálculo. El costo es un endpoint con más responsabilidades; se mantiene acotado a
lectura y a cinco secciones.

### Módulo `app/dashboard/`

Se crea un repositorio con consultas SQL agregadas, schemas Pydantic y un router. No
se reutilizan los repositorios existentes porque sus métodos están orientados a
listados paginados, no a agregados. El router no necesita dependencias de COROS.

### Periodo y zona horaria

`from = today - (days - 1)` y `to = today`, ambos en UTC, coherente con
`ActivityRepository`. El día actual queda incluido. Un `days` fuera de `1..90` lo
rechaza FastAPI con `422` mediante `Query`.

### Cálculos

- Actividades: `count`, `sum(distance_meters)`, `sum(duration_seconds)`,
  `avg(avg_hr)` y agrupación por `sport_type`/`sport_name`.
- Ritmo promedio: `sum(duration_seconds) / sum(distance_meters)` convertido a
  segundos por kilómetro, solo con filas que tienen ambas métricas. No se usa el
  promedio de ritmos individuales porque sobrepondera las salidas cortas.
- Salud: último registro del periodo por fecha; promedios con `avg()` de los campos
  no nulos, redondeados a entero. Los días sin un indicador no cuentan para ese
  promedio.
- Plan activo: el plan con `lower(status) = 'in progress'` y `start_date` más
  reciente. Las próximas sesiones salen de `scheduled_workouts` con `date >= today`,
  ordenadas por fecha e id, límite 5.
- Competencias recientes: las 3 con fecha más reciente, sin filtrar por periodo,
  porque una competencia es un evento esporádico.
- Actividades recientes: las 5 con `started_at` más reciente, sin filtrar por
  periodo, para que el dashboard no quede vacío si el usuario no entrenó esta
  semana.

### Sin caché

La primera versión consulta la base en cada petición. Con datos personales y los
índices actuales el costo es bajo; una caché o una vista materializada se evalúan
solo si el volumen lo justifica.

## Risks / Trade-offs

- **Consultas de agregación sobre `activities.started_at` sin índice** → aceptable
  para el volumen personal; si crece, agregar un índice en una migración aparte.
- **Endpoint con varias secciones** → schemas explícitos y tests por sección para
  evitar regresiones.
- **Plan activo depende de un texto de COROS (`In progress`)** → comparación sin
  distinguir mayúsculas y `null` cuando no coincide; no se inventa un estado.
- **Promedios de salud con pocos días** → se documenta que son descriptivos, no
  médicos, y se ignoran nulos.

## Migration Plan

No hay migraciones ni cambios de esquema. Se despliega el módulo y el router; el
rollback consiste en retirar la ruta y el módulo. No afecta datos existentes.

## Open Questions

Ninguna.
