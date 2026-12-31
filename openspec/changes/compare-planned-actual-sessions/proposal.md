# Proposal

## Why

Los planes y las actividades realizadas se conservan, pero Mamayo no ofrece una comparación por sesión para todos los deportes ni permite corregir una asociación ambigua. Esto dificulta revisar qué se planificó frente a lo que se registró, especialmente si la actividad ocurrió otro día o el workout no tiene fases.

## What Changes

- Incorporar una comparación planificado/realizado por sesión para todos los deportes, usando únicamente métricas disponibles y mostrando detalle por fases solo cuando la sesión tenga estructura utilizable.
- Asociar automáticamente solo una sesión y una actividad compatibles del mismo día local; permitir vincular y desvincular manualmente cuando la fecha sea distinta o la coincidencia automática no sea única.
- Normalizar códigos COROS conocidos para reconocer deportes equivalentes en sesiones y actividades (por ejemplo, `100` como running), sin modificar los datos crudos de origen.
- Limitar la relación a una actividad real por sesión planificada y una sesión planificada por actividad.
- Agregar a la PWA una vista interna del calendario con la comparación y controles para gestionar el vínculo. Una sesión sin actividad asociada se mostrará como pendiente de asociación, no como incumplida.
- Mantener la sincronización de COROS de solo lectura y excluir el catálogo e historial longitudinal de ejercicios de este cambio.

## Capabilities

### New Capabilities

- `web-session-comparison`: consulta móvil y de escritorio de sesiones planificadas, sus actividades asociadas y la comparación disponible, con vínculo manual.

### Modified Capabilities

- `training-plans`: comparar cada sesión con una actividad y mantener asociaciones automáticas o manuales sin que la re-sincronización las duplique o borre.
- `activity-session-detail`: preferir el vínculo explícito al buscar la estructura planificada; conservar el detalle por fases solo cuando haya estructura y medidas compatibles.
- `web-dashboard`: ofrecer un acceso interno a la vista de seguimiento sin quitar los atajos existentes a COROS.

## Impact

- API de planes y calendario, asociación entre `ScheduledWorkout` y `Activity`, comparación de métricas y sus pruebas.
- Migración y contratos OpenAPI para consultar y gestionar los vínculos.
- PWA SvelteKit: nueva vista, acceso desde Inicio, estados de carga/error/vacío y controles de vínculo.
- No requiere cambios en COROS ni dependencias nuevas. Los datos no disponibles no se estiman y el vínculo manual no altera la actividad ni el plan de origen.
