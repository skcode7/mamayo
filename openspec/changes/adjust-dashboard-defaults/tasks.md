# Tasks

## 1. Dashboard

- [x] 1.1 Cambiar el periodo inicial a 7 días y verificar que la primera consulta use `days=7`.
- [x] 1.2 Quitar el subtítulo “Las últimas tres, aunque estén fuera del periodo” de actividades y competencias; verificar que los títulos, listas y enlaces se conserven.
- [x] 1.3 Actualizar `docs/web.md` y `apps/web/README.md`; verificar que el periodo documentado sea 7.

## 2. Verificación

- [x] 2.1 Ejecutar `pnpm check` y `pnpm build`.
- [x] 2.2 Revisar el dashboard en 360 px y escritorio: 7 días activo, sin subtítulos y sin desbordes.
- [x] 2.3 Ejecutar `openspec validate adjust-dashboard-defaults --strict`.

## Workflow follow-up

- Archivar `adjust-dashboard-defaults` después de la revisión.
