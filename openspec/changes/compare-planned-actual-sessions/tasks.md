# Tasks

## 1. Asociación persistente y coincidencia segura

- [x] 1.1 Añadir la asociación manual 1:1 y el estado de exclusión automática a `ScheduledWorkout` con migración aditiva; verificar persistencia, unicidad y conservación durante re-sincronizaciones con `uv run pytest tests/test_plans_repository.py`.
- [x] 1.2 Ampliar la coincidencia automática a deportes conocidos y sesiones `origin: "app"`, usando fecha local y pareja única sin exigir fases; preferir vínculos explícitos y probar ambigüedad, zona horaria, exclusión manual y detalle de sesión con `uv run pytest tests/test_plans_matching.py tests/test_session_detail.py`. Documentar las reglas en `docs/plans.md`.

## 2. API de comparación y vínculos

- [x] 2.1 Extender `GET /training-schedule` con resumen seguro de actividad asociada y comparación de métricas disponibles por sesión; incluir detalle por fases solo cuando corresponda y probar respuestas completas, parciales y sin asociación con `uv run pytest tests/test_plans_router.py`.
- [x] 2.2 Añadir operaciones para vincular y desvincular manualmente, con validación 1:1, compatibilidad deportiva y errores accionables; probar persistencia, conflictos y actividad inexistente con `uv run pytest tests/test_plans_router.py tests/test_plans_repository.py`. Documentar rutas y ejemplos en `docs/plans.md`.

## 3. Vista PWA de seguimiento

- [x] 3.1 Crear `/training-schedule` con tarjetas por sesión, comparación disponible, selección de actividad y acciones de vínculo; implementar estados de carga, error y vacío, actualizar `docs/web.md` y verificar el contrato TypeScript con `pnpm check`.
- [x] 3.2 Agregar desde Inicio el acceso interno sin quitar el atajo a COROS; revisar teclado, estados y composición a 360 px y escritorio, y validar la PWA con `pnpm check && pnpm build`.

## 4. Integración

- [x] 4.1 Ejecutar `uv run pytest` en `apps/api`, regenerar los tipos OpenAPI con la API local disponible (`pnpm generate:api`) y verificar `pnpm check && pnpm build` en `apps/web`; resolver cualquier incompatibilidad entre el contrato, la vista y los servicios.
- [x] 4.2 Validar los artefactos con `openspec validate compare-planned-actual-sessions --strict` y comprobar que la migración conserva vínculos manuales tras re-sincronizar o reprogramar una sesión.
- [x] 4.3 Normalizar los códigos de deporte de sesiones y actividades para asociaciones manuales y automáticas, mostrar el nombre canónico en la vista, conservar intacta la estructura cruda y documentar el mapeo; probar códigos equivalentes como `100` con `uv run pytest tests/test_plans_matching.py tests/test_plans_router.py tests/test_plans_repository.py tests/test_session_detail.py` y validar `pnpm check && pnpm build`.
