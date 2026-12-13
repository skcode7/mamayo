# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear la migración `0022_workout_suggestion` con `target_date`, `status`, contenido de la propuesta, `phases` JSON, `scheduled_workout_id`, trazabilidad del modelo, `prompt`, `error`, tokens y fechas; verificar upgrade, downgrade y upgrade en base temporal.
- [x] 1.2 Agregar `scheduled_workouts.origin` con valores `coros` y `app` (por defecto `coros`) y el modelo `WorkoutSuggestion`; verificar que las filas existentes queden como `coros`.
- [x] 1.3 Garantizar máximo una sugerencia `pending` por fecha y máximo una sesión local por sugerencia; verificar con pruebas de repositorio.

## 2. Generación y contexto

- [x] 2.1 Crear el prompt de sugerencia que pida JSON con deporte, duración, intensidad, fases y justificación, usando `build_workout_context` y preferencias; verificar con pruebas de contexto completo, parcial y sin preferencias.
- [x] 2.2 Validar la respuesta con Pydantic y rechazar deportes fuera de la lista, fases vacías o fuerza con ejercicios; verificar con respuestas válidas, JSON inválido y campos faltantes.
- [x] 2.3 Implementar el servicio que resuelve `workout_generation`, llama al proveedor, guarda `pending` y marca la pendiente anterior como `superseded`; verificar estados, error del proveedor y ausencia de modelo/clave.

## 3. Aprobación y sesión local

- [x] 3.1 Implementar la aprobación transaccional que crea la sesión en `scheduled_workouts` con `origin='app'`, `external_key='suggestion:<id>'`, fecha, deporte, nombre, duración y estructura, y vincula la sugerencia; verificar que no escribe en COROS.
- [x] 3.2 Verificar idempotencia y errores: aprobación repetida `409`, reintento con el mismo `external_key` sin duplicar y fallo de creación sin cambiar la sugerencia.
- [x] 3.3 Verificar que el sync de COROS conserva las sesiones `origin='app'` y no las duplica; agregar pruebas de sincronización.
- [x] 3.4 Asegurar que la correspondencia actividad↔workout ignora las estructuras de sugerencia sin `sections`; verificar con una sesión local aprobada.

## 4. Endpoints

- [x] 4.1 Exponer `POST /workouts/suggestions` con fecha objetivo opcional; verificar generación, `409` si ya hay sesión, `503` sin configuración y `502` con respuesta inválida.
- [x] 4.2 Exponer la consulta de la sugerencia más reciente por fecha y las acciones `approve` y `dismiss`; verificar `200`, `404` y `409` por decisión repetida, y que la sesión local aparece en el calendario.
- [x] 4.3 Documentar el flujo, los estados, la sesión local y la ausencia de escritura en COROS en `docs/workout-suggestion.md`; verificar enlaces desde `docs/ai.md`, `docs/plans.md` y `docs/dashboard.md`.

## 5. Inicio

- [x] 5.1 Crear `WorkoutSuggestionCard.svelte` con fases, justificación y acciones generar, regenerar, aprobar y descartar; verificar estados de carga, error y configuración ausente.
- [x] 5.2 Mostrar la tarjeta en Inicio cuando no haya sesión para el día siguiente o exista una sugerencia pendiente; verificar que no aparezca si hay sesión planificada y que al aprobar la sesión local aparezca como próximo workout, distinguida como generada por la app.
- [x] 5.3 Regenerar el schema web y agregar las funciones tipadas; verificar con `pnpm check`.
- [x] 5.4 Verificar en 360 px y escritorio con Playwright: generar, aprobar, descartar, regenerar, sesión local visible, sin desbordes y con foco por teclado.

## 6. Verificación final

- [x] 6.1 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa.
- [x] 6.2 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [x] 6.3 Probar en local con una fecha sin sesión planificada y con el modelo configurado; verificar que la sugerencia usa contexto real, que la aprobación crea la sesión local y que no se escribe en COROS.
- [x] 6.4 Ejecutar `openspec validate add-workout-suggestion --strict`; verificar que queda listo para archivar.

## Workflow follow-up

- Desplegar API y PWA juntas y probar una generación real en producción.
- Recoger si la propuesta es útil antes de planificar la fase 3 (crear en COROS desde la sesión local).
- Actualizar `CHANGELOG.md` y archivar el change al terminar.
