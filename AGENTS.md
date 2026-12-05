# AGENTS.md

Este archivo solo agrega reglas operativas para agentes. El contexto del proyecto
está en `README.md`; no repetirlo aquí.

## Antes de empezar

1. Leer `README.md` completo.
2. Leer el brief y el stack en `info/` (local, ignorado por Git).
3. Antes de tocar COROS, leer `info/guia_prueba_mcp_coros_python.md`.
4. Respetar la sección **Seguridad** del README.

## Reglas de operación

- No asumir que los comandos del README ya funcionan: verificarlos antes de
  ejecutarlos y no inventar alternativas.
- No agregar dependencias, scaffolding ni estructura de carpetas sin un change
  aprobado.
- Planificar con OpenSpec según el README. Generar los artefactos con los comandos,
  no a mano.
- Al archivar un change, agregar su entrada en `CHANGELOG.md`, regenerar el JSON con
  `pnpm changelog:build` desde `apps/web` y verificar con `pnpm changelog:check`.
- Seguir el orden de hitos y el primer paso crítico definidos en el README.
- Respetar las convenciones de Git y commits del README.
- Al actualizar este archivo, no duplicar contenido del README: enlazar a la
  sección correspondiente.

## Deploy de producción con Coolify CLI

La guía de configuración, variables y recuperación está en
[`docs/production.md`](docs/production.md). Para desplegar Mamayo:

1. Confirma la rama y el estado del repositorio con `git status --short --branch`.
   Ejecuta las pruebas pertinentes y despliega únicamente commits intencionales de
   `main`; no incluyas cambios locales ajenos. Si hay commits locales que deben
   publicarse, súbelos a `origin/main` solo cuando el usuario haya pedido el deploy.
2. Verifica el contexto con `coolify context verify`. Revisa `coolify project list` y
   `coolify app list`; trabaja solo en el proyecto **Mamayo**, environment
   **production** y recursos `mamayo-api` y `mamayo-app`. Sus dominios son
   `fitapi.carlosencalada.dev` y `fit.carlosencalada.dev`, respectivamente.
3. Antes de desplegar, confirma en Coolify que `mamayo-app` usa el build pack
   **Dockerfile**, puerto `80` y `PUBLIC_API_URL` como variable de build
   (`https://fitapi.carlosencalada.dev`). La API debe conservar
   `post_deployment_command: alembic upgrade head`.
4. Despliega solo la API y la PWA:

   ```bash
   coolify deploy batch mamayo-api,mamayo-app
   ```

   No despliegues ni hagas público `mamayo-db`; conserva `pgvector` y su red privada.
   No crees un worker ni recursos temporales sin código versionado y un change aprobado.
5. Obtén los UUID de las aplicaciones con `coolify app list` y revisa sus últimos
   despliegues con `coolify app deployments list <uuid> --format json`. Continúa solo
   cuando ambos hayan terminado correctamente. Si falla alguno, revisa sus logs con
   `coolify app deployments logs <uuid> <deployment-uuid> --lines 80`; no muestres ni
   copies tokens, contraseñas o valores de entorno.
6. Valida con HTTPS:

   ```bash
   curl --fail --silent --show-error https://fitapi.carlosencalada.dev/health
   curl --fail --silent --show-error https://fitapi.carlosencalada.dev/auth/status
   curl --fail --silent --show-error https://fit.carlosencalada.dev/
   curl --fail --silent --show-error https://fit.carlosencalada.dev/login
   curl --fail --silent --show-error https://fit.carlosencalada.dev/activities
   ```

   Comprueba también `/_app/env.js`, `/sw.js`, `/manifest.webmanifest` y que un asset
   inexistente responda `404`. Al terminar, vuelve a ejecutar `coolify app list` y
   confirma que Mamayo tenga solo `mamayo-api` y `mamayo-app`; no dejes recursos
   `*-runtime` ni clones. Si la validación falla, detente y sigue la recuperación de
   [`docs/production.md`](docs/production.md); no elimines recursos ni reviertas la
   base de datos sin autorización.

## Idioma

- Escribir la interfaz, los mensajes y la documentación en español de Ecuador: tú
  (define, quieres, revisa), no voseo (definí, querés).

## Interfaz

- Priorizar interfaces limpias y bien organizadas: jerarquía visual clara, secciones
  con un propósito y sin elementos redundantes.
- Diseñar siempre mobile first; verificar primero en 360 px y luego en escritorio.
- Mantener estados de carga, error, vacío y sin conexión, con foco visible y
  controles operables por teclado.
- Cuidar los detalles de composición: alineación, jerarquía, espaciado y ubicación de
  acciones. El título principal no se desplaza por acciones secundarias.
- En listados, la acción “Volver” va en la zona derecha del encabezado, en lugar del
  contador de registros.
- En móvil, los listados muestran 2–3 columnas por card (título destacado y
  metadatos) en lugar de una tabla con scroll horizontal.
- Antes de dar una interfaz por terminada, revisar 360 px, escritorio y consistencia
  entre pantallas.
