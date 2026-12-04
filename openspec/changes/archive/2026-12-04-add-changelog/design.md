# Design

## Context

El repositorio ya usa OpenSpec con 23 changes archivados y una PWA estática
(`adapter-static`, SPA) que se construye dentro de `apps/web`. El build de Docker usa
`apps/web` como contexto, así que los archivos de la raíz del repo no existen dentro
de la imagen. Ver `proposal.md` para la motivación.

Restricciones que condicionan el diseño:

- La PWA funciona sin conexión y no debe depender de la API para contenido estático.
- No se agregan dependencias nuevas al proyecto.
- El historial es personal y curado: no necesita autenticación ni backend propio.
- `docs/changelog.md` ya existe y documenta el watcher del MCP de COROS.

## Goals / Non-Goals

**Goals:**

- Una sola fuente editable a mano (`CHANGELOG.md`) y un artefacto derivado para la PWA.
- Que un cambio en el Markdown sea detectable antes de desplegar.
- Que el historial se vea bien en 360 px y en escritorio, sin trabajo de backend.

**Non-Goals:**

- Generar el historial desde git o desde los changes automáticamente.
- Exponer el historial por API, con paginación o búsqueda.
- Sincronizar el estado de «visto» entre dispositivos.
- Notificaciones push o banners automáticos al actualizar.

## Decisions

### 1. `CHANGELOG.md` como fuente única con gramática acotada

Se usa un subconjunto estricto del formato Keep a Changelog para poder parsearlo con
expresiones regulares, sin Markdown parser:

```markdown
# Historial de cambios

## [0.6.0] - 2026-12-04

### Agregado
- Historial versionado y vista «Novedades» en la PWA
  (`change: add-changelog`).
```

- Encabezado de versión: `## [x.y.z] - YYYY-MM-DD`.
- Secciones: `### Agregado`, `### Cambiado`, `### Corregido`, `### Eliminado`,
  `### Seguridad`.
- Ítem: `- texto` en una o varias líneas; sufijo opcional
  `` (`change: nombre`) `` al final.
- Sin sección «Sin publicar»: las entradas se agregan al archivar, no antes.

*Alternativas descartadas:* Markdown libre con un parser real (dependencia nueva y
salida no determinista) y HTML escrito a mano (peor de mantener y de revisar).

### 2. JSON generado y versionado dentro de `apps/web`

`scripts/changelog-to-json.mjs` (Node ≥ 22, sin dependencias) lee el Markdown y
escribe `apps/web/src/lib/changelog.generated.json`. El archivo se **commitea** y la
PWA lo importa estáticamente, por lo que viaja en el bundle y funciona sin red.

*Por qué no generarlo en el build:* el contexto de Docker es `apps/web` y
`CHANGELOG.md` no está disponible dentro de la imagen. Cambiar el contexto o el
`base directory` de Coolify para un archivo de documentación agrega riesgo de
despliegue sin beneficio.

*Por qué no leerlo desde `static/` en tiempo de ejecución:* obliga a una petición de
red y a precachear el archivo; el import estático ya queda en el bundle y falla en
build si el JSON falta.

Esquema:

```json
{
  "schemaVersion": 1,
  "versions": [
    {
      "version": "0.6.0",
      "date": "2026-12-04",
      "sections": [
        {
          "kind": "added",
          "items": [{ "text": "…", "change": "add-changelog" }]
        }
      ]
    }
  ]
}
```

El script ordena versiones y secciones por su orden canónico, usa 2 espacios y salto
final, y no incluye fecha de generación: la misma entrada produce el mismo archivo.

### 3. Verificación con `changelog:check`

Dos comandos en `apps/web/package.json`, porque es el único `package.json` del repo:

| Comando | Efecto |
|---|---|
| `pnpm changelog:build` | Regenera el JSON desde el Markdown |
| `pnpm changelog:check` | Falla si el JSON no coincide o si falta un change archivado |

La cobertura se valida leyendo `openspec/changes/archive/*/`: el nombre del directorio
sin el prefijo `YYYY-MM-DD-` debe aparecer al menos una vez como `change:` en el
historial. Así, archivar sin documentar rompe la verificación en el siguiente chequeo
local o de CI. El script no escribe nada en modo verificación.

### 4. Estado de «visto» en el cliente

`localStorage` con la clave `mamayo.changelog.lastSeen` guarda la última versión vista.
La comparación es numérica por componentes (`0.10.0 > 0.9.0`). Si no hay valor, se
considera todo como no leído; al montar `/novedades` se escribe la versión más
reciente. El indicador es un punto naranja junto al texto, con etiqueta accesible, y
el texto «Novedades» va en negrita.

*Alternativa descartada:* persistir el estado en la API. Agrega tabla, migración y
endpoint para un dato de conveniencia, y el proyecto es de un solo usuario con varios
dispositivos posibles; el estado local es suficiente y explícito.

### 5. Entrada en el menú de usuario

`UserMenu.svelte` recibe una prop opcional `hasUnreadChangelog` y renderiza la entrada
antes de «Sincronizar». El cálculo vive en el layout o en la página que monta el menú,
leyendo el JSON importado y `localStorage`. No se agrega una ruta protegida nueva: el
guard de sesión existente ya cubre `/novedades`.

*Alternativa descartada:* un enlace en el encabezado del perfil. El menú de usuario es
el patrón establecido para acciones transversales y ya concentra perfil, sync y COROS.

### 6. Separación de nombres con el watcher de COROS

`docs/changelog.md` → `docs/coros-changelog-watch.md`. Se actualizan las tres
referencias existentes (`README.md` ×2 y `docs/production.md`). El nombre del archivo
raíz queda en mayúsculas, como marca la convención de Keep a Changelog y la costumbre
de GitHub.

### 7. Retrospectiva en cinco versiones

| Versión | Fecha | Tema |
|---|---|---|
| 0.1.0 | 2026-11-29 | Integración COROS: validación MCP, OAuth, actividades, salud, planes |
| 0.2.0 | 2026-11-30 | Dashboard y PWA base: shell, API de resumen, competencias, watcher del MCP |
| 0.3.0 | 2026-12-01 | Historial y entrenamiento: CRUD, notas + IA, dashboard refinado, objetivo semanal |
| 0.4.0 | 2026-12-02 | Acceso, perfil y sincronización: OTP, onboarding, sync manual, contexto de análisis |
| 0.5.0 | 2026-12-03/04 | Marca y producción: identidad zancada, días iniciales, despliegue de la PWA |
| 0.6.0 | 2026-12-04 | Historial de cambios y vista Novedades |

Cada ítem referencia su change. Los changes aún abiertos se incorporan cuando se
archiven.

## Risks / Trade-offs

- **Copia derivada del Markdown** → `changelog:check` la detecta y el JSON se regenera
  con un comando; el archivo generado lleva el sufijo `.generated.json`.
- **El indicador depende de `localStorage`** → reinstalar la PWA o cambiar de navegador
  vuelve a marcar como no leído; es el comportamiento aceptado para un dato de
  conveniencia.
- **Verificación de cobertura acoplada a `openspec/changes/archive/`** → si la
  estructura de archivo cambia, hay que ajustar el script; se documenta la ruta y el
  mensaje de error la nombra.
- **Historial curado, no exhaustivo** → no reemplaza `git log`; se documenta esa
  expectativa en el README y en `AGENTS.md`.
- **Crecimiento del bundle** → el JSON es texto de decenas de KB; el historial completo
  se importa una sola vez y no se pagina.

## Migration Plan

1. Crear `CHANGELOG.md` con las versiones 0.1.0 a 0.6.0.
2. Agregar el script y los comandos; generar el JSON y verificar con
   `pnpm changelog:check`.
3. Renombrar `docs/changelog.md` y actualizar referencias.
4. Agregar `/novedades`, la entrada del menú y el indicador.
5. Actualizar README, `docs/web.md` y `AGENTS.md`.

Rollback: revertir el commit del cambio. El historial y el JSON son archivos nuevos; el
renombrado de `docs/changelog.md` se revierte con el mismo commit. No hay migraciones
de base de datos ni cambios de contrato con la API.
