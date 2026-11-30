# Tasks

## 1. Modelo y migración

- [ ] 1.1 Crear los modelos `SourceWatch` y `ChangelogEvent` con hashes, ETag, Last-Modified y errores; verificar que importen y que las columnas existan.
- [ ] 1.2 Crear la migración de Alembic y sembrar la fuente primaria del changelog de GitHub; verificar `upgrade head` y `downgrade base`.
- [ ] 1.3 Implementar el repositorio de fuentes y eventos con actualización de estado y consulta paginada; verificar con tests.

## 2. Fetcher y detección

- [ ] 2.1 Implementar el fetcher HTTP con timeout, user-agent y headers condicionales; verificar `200`, `304`, error de red y timeout con `httpx.MockTransport`.
- [ ] 2.2 Implementar normalización y hash SHA-256 del contenido; verificar que cambios de saltos de línea no generen eventos falsos.
- [ ] 2.3 Implementar el resumen de diff limitado y la creación de eventos solo cuando cambia el hash; verificar con contenido idéntico y modificado.

## 3. Servicio y API

- [ ] 3.1 Implementar el servicio de chequeo para una o varias fuentes, continuando ante errores; verificar el resumen por fuente.
- [ ] 3.2 Implementar `POST /integrations/coros/changelog/check`; verificar la ejecución y el resumen.
- [ ] 3.3 Implementar `GET /integrations/coros/changelog/events` y `GET /integrations/coros/changelog/status`; verificar que no expongan contenido completo innecesario.

## 4. Programación y documentación

- [ ] 4.1 Crear `scripts/check_changelog.py` o un entrypoint equivalente para cron/Coolify; verificar que ejecute el mismo servicio.
- [ ] 4.2 Documentar las fuentes, la frecuencia diaria, los límites y el carácter solo informativo del watcher.

## 5. Verificación final

- [ ] 5.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 5.2 Levantar Docker, aplicar migraciones y ejecutar un chequeo real del changelog.
- [ ] 5.3 Ejecutar `openspec validate monitor-coros-changelog --strict` y verificar que el cambio es válido.
- [ ] 5.4 Verificar que una segunda ejecución sin cambios no cree eventos duplicados.

## Workflow follow-up

- Archivar el cambio después de revisar un chequeo real.
- La notificación push o email queda para un cambio posterior.
