# Tasks

## 1. Modelo y migración

- [x] 1.1 Crear la migración `0018_analysis_inputs` con `activity_notes.kind` (default `intention`) y la tabla `activity_exercise_feedback` con su restricción única; verificar upgrade y downgrade en base temporal y que las notas existentes quedan como `intention`.
- [x] 1.2 Agregar `kind` a los modelos, repositorios y contratos de notas; verificar que `indication` no se crea desde `POST /activities/{id}/notes` (422) y que las notas sin tipo se guardan como `intention`.

## 2. Retroalimentación por ejercicio

- [x] 2.1 Implementar la clave `categoría:subtipo` agrupando los sets de trabajo por esa clave; verificar con sets de prueba que la clave es estable y que cada ejercicio ocupa una fila.
- [x] 2.2 Exponer `GET /activities/{id}/exercise-feedback` y `PUT /activities/{id}/exercise-feedback/{exercise_key}`; verificar crear, reemplazar, texto vacío con `204`, actividad inexistente con `404`.

## 3. Análisis e indicación

- [x] 3.1 Aceptar `indication` opcional (máximo 1000 caracteres) en `POST /activities/{id}/analysis`, guardar la nota `indication` y pasarla al prompt; verificar con y sin indicación, y que más de 1000 caracteres responde `422` sin llamar al proveedor.
- [x] 3.2 Reorganizar el prompt en intención, indicación, retroalimentación de sesión y una sección de retroalimentación por ejercicio debajo de la tabla; verificar con un test de contenido que cada sección aparece una vez y que se indica cuando no hay datos.
- [x] 3.3 Ajustar la instrucción final para considerar la retroalimentación sin inventar cargas ni ejercicios; verificar en el prompt generado.

## 4. Pantalla de análisis

- [x] 4.1 Regenerar el schema web y agregar funciones tipadas para indicación, retroalimentación de sesión y retroalimentación por ejercicio; verificar `pnpm check`.
- [x] 4.2 Agregar el campo de indicación y generar con él; verificar que la nota aparece en la lista de notas de la actividad.
- [x] 4.3 Mostrar la tabla de ejercicios con series, repeticiones, peso, tiempo, descanso y FC, y un campo de retroalimentación por fila que guarda al salir del campo; verificar guardado sin recargar.
- [x] 4.4 Agregar el campo de retroalimentación de la sesión como nota `feedback` y el selector de tipo en el diálogo de notas; verificar listado y edición.
- [x] 4.5 Revisar la pantalla en 360 px y escritorio: tarjetas en móvil, tabla en escritorio, foco visible, teclado y sin desbordes; verificar también el caso sin detalle de series.

## 5. Documentación y verificación

- [x] 5.1 Documentar los tipos de nota, la indicación y la retroalimentación por ejercicio en `docs/activity-notes.md`, `docs/ai.md` y `docs/web.md`; verificar enlaces y ejemplos.
- [x] 5.2 Ejecutar `uv run pytest` en `apps/api/` y verificar la suite completa.
- [x] 5.3 Ejecutar `pnpm check` y `pnpm build` en `apps/web/`; verificar 0 errores.
- [x] 5.4 Probar con una actividad real de fuerza: indicación, retroalimentación de sesión y por ejercicio, y análisis; verificar que el prompt guardado contiene cada sección.
- [x] 5.5 Ejecutar `openspec validate add-analysis-inputs --strict`; verificar que el cambio queda listo para archivar.

## Workflow follow-up

- Renumerar la migración del cambio `add-workout-foundation` de `0018` a `0019` al implementarlo.
- Preparar el cambio B `add-strength-progress` sobre la clave de ejercicio definida aquí.
- Revisar en cambio C si `queryWorkoutDetails` devuelve fuerza antes de diseñar la biblioteca.
