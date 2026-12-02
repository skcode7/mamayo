# Tasks

## 1. Métricas y formato del prompt

- [x] 1.1 Agregar ritmo ajustado, mejor kilómetro, cadencia máxima y velocidad máxima a las métricas y al prompt; verificar que aparezcan cuando existan y se omitan cuando falten.
- [x] 1.2 Detectar el bloque de calidad y las recuperaciones caminando a partir de notas y laps; verificar con el 4x20 del 26-nov y con una actividad sin notas.
- [x] 1.3 Mover la intención y las notas al inicio del prompt; verificar que una actividad sin notas muestre “sin intención declarada”.
- [x] 1.4 Pasar resumen, laps, splits y sets a tablas Markdown con encabezados claros; verificar que no queden bloques JSON ni TOON.

## 2. Contexto histórico y actual

- [x] 2.1 Implementar la consulta del objetivo y progreso de la semana de la actividad y de la semana actual; verificar con una actividad antigua y con la semana en curso.
- [x] 2.2 Agregar el historial reciente de 14 días antes de la actividad y de los últimos 7 días actuales; verificar runs, fuerza, gym cardio y kilómetros.
- [x] 2.3 Buscar la próxima sesión después de la actividad y la próxima desde hoy; verificar fecha, deporte, duración y código o descripción disponible.
- [x] 2.4 Integrar los bloques “Contexto histórico” y “Contexto actual” en el prompt; verificar que la lectura use el pasado y la recomendación use hoy.
- [x] 2.5 Manejar contexto faltante sin inventar: sin objetivo, sin historial, sin próxima sesión o solo con códigos; verificar los mensajes del prompt.

## 3. Contrato de respuesta

- [x] 3.1 Cambiar la instrucción a tres secciones: lectura de la sesión, qué cuidar y para la próxima; verificar la respuesta con una actividad de running.
- [x] 3.2 Prohibir afirmar que falta un dato presente en laps/splits y pedir que la recomendación use el contexto actual; verificar con la sesión del 26-nov.
- [x] 3.3 Verificar que no se inventen sesiones, ejercicios ni kilómetros cuando el plan solo trae un código.

## 4. Documentación y verificación

- [x] 4.1 Actualizar `docs/fit-metrics.md` y `docs/ai.md` con el formato Markdown, el bloque de calidad y los contextos histórico/actual; verificar que coincidan con el prompt.
- [x] 4.2 Agregar tests del prompt con notas, intervalos, objetivo semanal, próxima sesión, actividad antigua y datos faltantes; verificar los casos.
- [x] 4.3 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [x] 4.4 Regenerar y revisar los análisis del 26-nov y del 29-nov; verificar que la respuesta use ritmo ajustado, cadencia máxima, calidad y contexto.
- [x] 4.5 Ejecutar `openspec validate improve-activity-analysis-context --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Implementar y archivar `improve-activity-analysis-context` después de revisar los análisis regenerados.
- Evaluar por separado un modelo más fuerte o `reasoning.effort=low`; no cambiar el default en este cambio.
- Validar la próxima sesión con un plan que tenga descripciones completas, no solo códigos.
