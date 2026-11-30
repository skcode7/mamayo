# Tasks

## 1. Modelo y persistencia

- [ ] 1.1 Crear el modelo `Competition` con clave lógica `(date, normalized_name, distance_meters)` y FK opcional a `activities`; verificar que importe y que las columnas existan.
- [ ] 1.2 Crear la migración de Alembic y verificar `upgrade head`/`downgrade base` contra PostgreSQL.
- [ ] 1.3 Implementar el repositorio con upsert, listado paginado, filtros y vínculo/desvínculo de actividad; verificar con tests.

## 2. Importación CSV

- [ ] 2.1 Implementar el parser CSV con encabezados, fechas, tiempos, distancias y validación por fila; verificar con filas válidas e inválidas.
- [ ] 2.2 Implementar la importación con resumen de importadas, actualizadas y omitidas; verificar idempotencia con el mismo CSV.
- [ ] 2.3 Documentar el formato CSV y un ejemplo; verificar que el ejemplo se importe sin errores.

## 3. API de competencias

- [ ] 3.1 Implementar `POST /competitions` y `GET /competitions` con paginación y filtros; verificar creación y listado.
- [ ] 3.2 Implementar `GET/PATCH/DELETE /competitions/{id}`; verificar actualización y borrado.
- [ ] 3.3 Implementar `POST /competitions/import`; verificar importación parcial y resumen de errores.
- [ ] 3.4 Implementar vínculo con actividad y validación de fecha/disciplina; verificar éxito, rechazo y borrado de actividad.

## 4. Documentación

- [ ] 4.1 Actualizar `README.md` y `apps/api/README.md` con los endpoints de competencias.
- [ ] 4.2 Documentar en `docs/` el CSV, la deduplicación y el vínculo con actividades.

## 5. Verificación final

- [ ] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 5.2 Levantar Docker, aplicar migraciones y verificar CRUD e importación.
- [ ] 5.3 Ejecutar `openspec validate add-competitions --strict` y verificar que el cambio es válido.
- [ ] 5.4 Importar el historial real y revisar el resumen de errores.

## Workflow follow-up

- Archivar el cambio después de cargar el historial histórico.
- El dashboard puede consumir competencias y actividades en un cambio posterior.
