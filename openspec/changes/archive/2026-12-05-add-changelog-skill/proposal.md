# Proposal

## Why

El flujo de `CHANGELOG.md` y «Novedades» construido en Mamayo resolvió un problema
que se repetirá en otros repositorios: decidir formato, versión, fuente de datos,
generación del JSON y verificación. Hoy ese conocimiento vive en los artefactos de un
change archivado y en scripts con rutas de Mamayo, así que llevarlo a otro proyecto
exige reconstruir las decisiones desde cero.

## What Changes

- Agregar `.opencode/skills/changelog-generator/SKILL.md`, una skill portable en
  español que guíe la creación y el mantenimiento de un historial versionado en
  cualquier repositorio.
- Incluir decisiones previas al trabajo (dónde vive el historial, esquema de
  versión, fuentes de contenido, si la app consume un JSON generado).
- Incluir el procedimiento: reconstruir entradas desde git, tags o changes
  archivados; escribir el Markdown con una gramática acotada; generar un JSON
  determinista sin dependencias; registrar comandos y verificación; conectar una
  vista de novedades cuando exista frontend; documentar la convención de
  mantenimiento.
- Incluir una lista de verificación y reglas de adaptación para que la skill sirva
  tanto en un repo con OpenSpec como en uno sin él.
- Mantener la skill libre de rutas y nombres exclusivos de Mamayo: usar marcadores
  genéricos y ejemplos, y remitir al script de este repo como referencia opcional.

## Capabilities

### New Capabilities

- Ninguna. El cambio agrega documentación para agentes, sin comportamiento nuevo en
  la aplicación; `.openspec.yaml` declara `skip_specs: true`.

### Modified Capabilities

- Ninguna.

## Impact

- Un archivo nuevo: `.opencode/skills/changelog-generator/SKILL.md`.
- Sin cambios en código de aplicación, dependencias, API, base de datos ni specs.
- La skill se puede copiar a otro repo como único archivo, sin estructura adicional.
