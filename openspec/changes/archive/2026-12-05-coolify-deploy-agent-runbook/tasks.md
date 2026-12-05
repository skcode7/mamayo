# Tasks

## 1. Runbook operativo en AGENTS.md

- [x] 1.1 Agregar una sección breve de deploy con Coolify CLI en `AGENTS.md`: verificar contexto y estado de Git, limitarse al proyecto Mamayo y a los recursos `mamayo-api`/`mamayo-app`, publicar `main` cuando el usuario haya pedido el deploy, ejecutar `coolify deploy batch mamayo-api,mamayo-app`, revisar el resultado y validar endpoints; enlazar `docs/production.md` para los detalles. Verificar que no se incluyan contraseñas, tokens ni credenciales y que los nombres y comandos estén presentes.
- [x] 1.2 Validar el change con `openspec validate coolify-deploy-agent-runbook --strict` y comprobar que el enlace a `docs/production.md` resuelve y que la sección agregada no contradice las reglas existentes de `AGENTS.md`.
