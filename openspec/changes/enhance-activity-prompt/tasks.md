# Tasks

## 1. Dependencia y modelo

- [ ] 1.1 Agregar `fitdecode` y crear la tabla `activity_fit_metrics` con migración; verificar `upgrade head` y `downgrade base`.

## 2. Parser FIT

- [ ] 2.1 Implementar la extracción de `session`, `lap` y métricas derivadas; verificar FC, ritmo, desnivel, cadencia, zancada, potencia, temperatura y campos nulos.
- [ ] 2.2 Implementar la detección de estructura con lap dominante y la ausencia de fases para splits regulares; verificar ambos casos con fixtures.
- [ ] 2.3 Crear un FIT fixture pequeño y anonimizado; verificar que el parser no dependa de datos reales.

## 3. Almacenamiento y backfill

- [ ] 3.1 Implementar el repositorio con upsert por `activity_id`, estado, versión y error; verificar reparseo sin duplicados.
- [ ] 3.2 Integrar el parseo en la sincronización cuando se descarga un FIT; verificar que un FIT inválido no aborte el sync.
- [ ] 3.3 Crear `scripts/parse_fit_metrics.py` para backfill por lotes; verificar que informe parseadas, omitidas y fallidas.
- [ ] 3.4 Implementar `GET /activities/{id}/fit-metrics`; verificar resumen, máximo 20 laps, `404` sin métricas y ausencia de series/claves S3.

## 4. Prompt enriquecido

- [ ] 4.1 Agregar el bloque de métricas FIT al prompt de `activity_analysis`; verificar resumen, estructura y hasta 12 laps.
- [ ] 4.2 Implementar el recorte de laps (primeros 6 y últimos 6) y el fallback sin métricas; verificar que no se inventen datos.
- [ ] 4.3 Verificar que el análisis siga usando `activity_analysis` con razonamiento desactivado.

## 5. Documentación y verificación final

- [ ] 5.1 Crear `docs/fit-metrics.md` y actualizar `docs/ai.md`, README y `apps/api/README.md`; verificar que el formato del prompt documentado coincida con el código.
- [ ] 5.2 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 5.3 Ejecutar el backfill sobre las actividades locales y revisar un análisis real con métricas FIT.
- [ ] 5.4 Verificar que la PWA siga sirviendo el shell, el manifest y el service worker.
- [ ] 5.5 Ejecutar `openspec validate enhance-activity-prompt --strict` y verificar que el cambio es válido.

## Workflow follow-up

- Archivar `add-activity-notes-ai` antes de implementar este cambio para evitar dos cambios abiertos sobre el mismo flujo de análisis.
- Implementar y archivar `enhance-activity-prompt` después de revisar un análisis real con FIT.
- Zonas de FC, carga y análisis de capturas quedan para cambios posteriores.
