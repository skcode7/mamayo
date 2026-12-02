# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear `ai_model_config`, `activity_notes` y `activity_analysis`, sembrar el modelo de texto con descuento y verificar `upgrade head` y `downgrade base`.

## 2. Proveedor y configuración

- [x] 2.1 Implementar `AIProvider`, el adaptador OpenRouter y la fábrica por proveedor; verificar 200, error HTTP, timeout y respuesta inválida con `httpx.MockTransport`.
- [x] 2.2 Implementar el repositorio y los endpoints `GET/POST/PATCH /ai/models`; verificar default único, alta, edición, `404` y que no se expongan claves.

## 3. Notas

- [x] 3.1 Implementar el modelo y repositorio de notas con listado, alta, edición y borrado; verificar orden y aislamiento por actividad.
- [x] 3.2 Implementar los endpoints anidados de notas; verificar CRUD, actividad eliminada `404`, nota ajena `404` y contenido vacío `422`.

## 4. Análisis

- [x] 4.1 Implementar el servicio de análisis con prompt, notas, modelo default, proveedor falso y guardado de éxito/error; verificar `503` sin modelo y `502` del proveedor.
- [x] 4.2 Implementar `POST/GET /activities/{id}/analysis`; verificar generación, consulta del último, `404` sin análisis y actividad eliminada.

## 5. Web

- [x] 5.1 Regenerar el schema de OpenAPI y agregar las funciones de cliente de notas y análisis; verificar `pnpm check`.
- [x] 5.2 Reemplazar los placeholders por el diálogo de notas con lista, alta, edición y borrado; verificar con respuestas mock.
- [x] 5.3 Implementar el diálogo de análisis con último resultado, generación, carga, error y modelo utilizado; verificar con respuestas mock.

## 6. Documentación y verificación final

- [x] 6.1 Crear `docs/ai.md` y `docs/activity-notes.md`, y actualizar `docs/activities.md`, `docs/web.md`, README, `apps/api/README.md` y `apps/web/README.md`.
- [x] 6.2 Agregar las variables `OPENROUTER_*` a `.env.example` y `docs/production.md`; verificar que no haya claves reales en el repo.
- [x] 6.3 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 6.4 Ejecutar `pnpm check`, `pnpm build` y Playwright de notas/análisis; verificar que todas pasen.
- [x] 6.5 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker.
- [x] 6.6 Ejecutar `openspec validate add-activity-notes-ai --strict` y verificar que el cambio es válido.

## 7. Ajuste de prompt por modelo

- [x] 7.1 Agregar `prompt_append` a `ai_model_config` con migración; verificar upgrade/downgrade.
- [x] 7.2 Incluir `prompt_append` en schemas, API y system prompt; verificar con un test de servicio.
- [x] 7.3 Documentar el campo y su uso; verificar que el prompt base se conserve.

## 8. Razonamiento y tipos de uso

- [x] 8.1 Sembrar `activity_analysis` con `reasoning.effort = none` y reenviar `reasoning` desde el adaptador; verificar el payload y una generación real sin razonamiento.
- [x] 8.2 Cambiar `use_type` a claves de proceso (`activity_analysis`, `plan_generation`, etc.) y actualizar servicio, tests y documentación; verificar que el análisis use el default correcto.

## Workflow follow-up

- Archivar el cambio después de revisar notas y análisis en el navegador.
- Audio, transcripción, imágenes y procesamiento asíncrono quedan para cambios posteriores.
