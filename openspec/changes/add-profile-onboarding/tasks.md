# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear `user_profile`, `body_measurements` y `fitness_snapshots` con migración; verificar upgrade/downgrade.
- [x] 1.2 Implementar repositorios de perfil, peso y fitness con perfil único y peso actual; verificar edición, historial y validaciones.

## 2. COROS y perfil

- [x] 2.1 Implementar parsers de `queryUserInfo` y `queryFitnessAssessmentOverview`; verificar altura, peso, nacimiento, género, nickname, VO2max, threshold y predicciones.
- [x] 2.2 Implementar `POST /profile/import-coros` como borrador sin pisar el perfil; verificar campos ausentes y COROS no conectado.
- [x] 2.3 Implementar zonas de FC desde FC máxima y edición manual; verificar que sin FC máxima no se inventen zonas.

## 3. API de perfil

- [x] 3.1 Exponer `GET /profile` y `PATCH /profile` con `onboarding_required`; verificar perfil vacío, edición y email de auth de solo lectura.
- [x] 3.2 Exponer `POST /profile/onboarding` para guardar perfil, primer peso, snapshot y objetivo semanal; verificar campos mínimos y onboarding ya completado.
- [x] 3.3 Exponer `POST /profile/weight` y `GET /profile/weight`; verificar peso actual, historial y peso inválido.
- [x] 3.4 Exponer `GET /profile/history?days=` con peso, fitness, sueño, HRV y FC de reposo; verificar días vacíos y límites del rango.
- [x] 3.5 Agregar tests de parsers, repositorio, API, onboarding e importación; verificar los casos.

## 4. PWA: onboarding, perfil y menú

- [x] 4.1 Crear `/onboarding` con importación, edición, peso, zonas y objetivo; verificar primer acceso, guardado, error y sin COROS.
- [x] 4.2 Redirigir a `/onboarding` cuando el perfil esté incompleto y al dashboard cuando esté completo; verificar ambos casos.
- [x] 4.3 Crear `/profile` con datos editables, peso, zonas, preferencias e historial; verificar guardado y actualización sin recargar.
- [x] 4.4 Reemplazar los botones del encabezado por el menú de usuario con Sincronizar, Abrir COROS, Salir y acceso al perfil; verificar acciones y cierre.
- [x] 4.5 Revisar onboarding, perfil y menú en 360 px y escritorio: foco, teclado, sin desbordes y estados de carga/error/vacío.
- [x] 4.6 Documentar en `docs/profile.md`, `docs/web.md` y README; verificar el flujo y las variables.

## 5. Verificación final

- [x] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar toda la suite.
- [x] 5.2 Ejecutar `pnpm check`, `pnpm build` y la verificación de PWA.
- [x] 5.3 Probar el onboarding con datos reales de COROS y revisar perfil, peso e historial.
- [x] 5.4 Ejecutar `openspec validate add-profile-onboarding --strict`.

## Workflow follow-up

- Implementar y archivar `add-profile-onboarding` después de revisar el onboarding.
- Gráficos, objetivos deportivos generales y push quedan para cambios posteriores.
- La generación de planes usará el perfil como contexto en un cambio posterior.
