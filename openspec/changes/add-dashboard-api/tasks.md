# Tasks

## 1. Contrato y agregados

- [ ] 1.1 Crear los schemas Pydantic del resumen y el helper de periodo; verificar que importen y que rechacen `days` fuera de `1..90`.
- [ ] 1.2 Implementar el repositorio con consultas agregadas de actividades, salud, plan activo, próximas sesiones y competencias; verificar con tests los totales, promedios con nulos y límites de listas.
- [ ] 1.3 Implementar el servicio que arme la respuesta, calcule el ritmo ponderado y redondee los promedios; verificar con tests de periodo y base vacía.

## 2. API y pruebas de contrato

- [ ] 2.1 Implementar `GET /dashboard/summary` con `days` validado y registrarlo en `app/main.py`; verificar la ruta en OpenAPI y una respuesta `200`.
- [ ] 2.2 Agregar tests de endpoint para el periodo predeterminado, `422`, base vacía y ausencia de `raw_payload_id`, `s3_key` y URLs firmadas.

## 3. Documentación

- [ ] 3.1 Crear `docs/dashboard.md` con el contrato, el periodo, los cálculos y los límites; verificar que los ejemplos coincidan con la respuesta real.
- [ ] 3.2 Actualizar `README.md` y `apps/api/README.md` con el endpoint; verificar que la documentación lo mencione.

## 4. Verificación final

- [ ] 4.1 Ejecutar `uv run pytest` en `apps/api/` y verificar que toda la suite pasa.
- [ ] 4.2 Consultar el resumen desde Docker con los datos reales y verificar totales y listas.
- [ ] 4.3 Ejecutar `openspec validate add-dashboard-api --strict` y verificar que el cambio es válido.
- [ ] 4.4 Consultar una base temporal vacía y verificar `200` con totales en cero, listas vacías y objetos nulos.

## Workflow follow-up

- Archivar el cambio después de revisar el resumen real.
- El scaffold de la PWA y los gráficos quedan para un cambio posterior.
