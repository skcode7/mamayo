# Proposal

## Why

Después del login falta el contexto personal que hace útil el análisis: altura, peso,
fecha de nacimiento, género, zonas de FC y métricas de condición física. COROS ya
expone parte de esos datos. También hace falta un lugar para editarlos y revisar su
historial.

El encabezado del dashboard acumula acciones. Un menú de usuario junto al selector de
periodo deja el dashboard más limpio y centraliza Sincronizar, Abrir COROS y Salir.

## What Changes

- Agregar perfil único de usuario con datos importados de COROS y editables.
- Guardar historial de peso con composición de báscula de bioimpedancia y snapshots
  de condición física.
- Mostrar historial de sueño, HRV y FC de reposo usando los datos de salud ya
  sincronizados, con grilla paginada.
- Configurar zonas de FC y preferencias básicas.
- Importar de COROS:
  - Altura.
  - Peso.
  - Fecha de nacimiento.
  - Género.
  - Nickname.
  - VO2max, threshold pace y predicciones.
- Comparar el borrador de COROS con el dato actual y aplicar solo lo que el usuario
  acepte.
- Agregar onboarding posterior al login cuando el perfil no esté completo.
- Agregar `/profile` con tabs **Datos**, **Peso** y **Sueño-HRV-FC**.
- Mover las acciones del encabezado a un **menú de usuario**:
  - Sincronizar.
  - Abrir COROS.
  - Salir.
  - Acceso al perfil.
- Mantener el selector 7/28/90 en el encabezado.
- No cambiar auth, sincronización, análisis ni generación de planes.

## Capabilities

### New Capabilities

- `profile`: perfil único, importación de COROS, peso, condición física e historial.
- `web-profile`: onboarding, página de perfil y menú de usuario.

### Modified Capabilities

- `web-dashboard`: los atajos de COROS y las acciones de sesión se mueven al menú de
  usuario; el selector de periodo permanece.

## Impact

- Migraciones para `user_profile`, `body_measurements`, `fitness_snapshots` y los
  campos de bioimpedancia.
- Nuevo módulo de perfil, parsers de `queryUserInfo` y
  `queryFitnessAssessmentOverview`, y endpoints.
- Nuevas rutas `/onboarding` y `/profile`.
- Cambio en el encabezado del dashboard y layout para onboarding.
- Historial de sueño/HRV/FC de reposo reutiliza `health_daily`.
- Tests de parsers, perfil, onboarding, peso, historial y API.
- Documentación en `docs/profile.md`, `docs/web.md` y README.
- Sin cambios en auth, migraciones de auth, sync manual ni prompt de IA.
