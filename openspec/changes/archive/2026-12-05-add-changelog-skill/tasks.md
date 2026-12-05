# Tasks

## 1. Contenido de la skill

- [x] 1.1 Crear `.opencode/skills/changelog-generator/SKILL.md` con frontmatter `name` y `description` en español, sección «Cuándo usarla» y una descripción clara de que la skill es portable; verificar que el archivo existe y que el frontmatter es válido.
- [x] 1.2 Documentar las decisiones iniciales: ubicación del historial, esquema de versión, fuentes de contenido y si hace falta un artefacto derivado para una PWA; verificar que se indican opciones y cuándo preguntar al usuario en lugar de asumir.
- [x] 1.3 Documentar el procedimiento de generación: reconstruir entradas desde git, tags o changes archivados, escribir Markdown con gramática acotada, generar JSON determinista sin dependencias, registrar comandos y verificación, y agregar la vista de novedades si hay frontend; verificar que cada paso tiene una comprobación observable.
- [x] 1.4 Documentar la convención de mantenimiento y una lista de verificación final; verificar que incluye actualizar el historial al cerrar un cambio, regenerar el artefacto derivado y revisar móvil/escritorio si hay UI.

## 2. Portabilidad y validación

- [x] 2.1 Revisar que la skill no contiene rutas ni nombres exclusivos de Mamayo; verificar con una búsqueda de `apps/web`, `Mamayo`, `CARLOS` y rutas `openspec/` absolutas, y sustituirlos por marcadores genéricos.
- [x] 2.2 Verificar que la skill se puede llevar a otro repo copiando solo el archivo `SKILL.md`, con una sección que explica qué adaptar del repo de origen; verificar leyendo el archivo completo.
- [x] 2.3 Ejecutar `openspec validate add-changelog-skill --strict` y confirmar que el change es válido con `skip_specs: true`, sin specs creadas.
