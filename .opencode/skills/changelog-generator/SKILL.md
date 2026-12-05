---
name: Generador de changelog
description: Crea y mantiene un historial de cambios versionado en cualquier repositorio. Decide formato y versiones, reconstruye entradas desde git, tags o cambios archivados, genera un artefacto derivado para la app, documenta la convención y verifica el resultado. Úsala cuando se pida un CHANGELOG.md, historial de versiones, novedades, registro de cambios o documentación de lanzamientos.
---

# Generador de changelog

Guía portable para crear y mantener un historial de cambios versionado. Vive en un
solo archivo: cópialo a `.opencode/skills/changelog-generator/SKILL.md` de cualquier
repo y ajusta los marcadores `<...>` al proyecto de destino.

La skill no asume framework, gestor de paquetes ni idioma del código. Sí asume que
el historial lo leen personas: es un resumen curado, no un volcado de `git log`.

## Cuándo usarla

- Crear `CHANGELOG.md` desde cero o reconstruir el historial de un repo existente.
- Agrupar commits, tags, releases o cambios archivados en versiones legibles.
- Agregar una vista de «Novedades» a una web o PWA que consuma el historial.
- Actualizar el historial al cerrar un cambio o publicar una versión.
- Llevar esta convención a otro repositorio.

## Principios

- **Una fuente editable.** El Markdown manda; cualquier JSON o pantalla es derivado.
- **Curado, no automático.** Resume resultados observables, no intenciones ni logs.
- **Sin invenciones.** Si una entrada no tiene evidencia en git, tags, releases o
  cambios archivados, pregunta antes de escribirla.
- **Sin dependencias nuevas** sin aprobación explícita. Prefiere la biblioteca
  estándar del lenguaje ya presente en el repo.
- **Idioma del repo.** Si no hay convención, usa español de Ecuador con tuteo
  (define, quieres, revisa), no voseo.

## Decisiones antes de escribir

Pregunta al usuario cuando la respuesta cambie el resultado; para los detalles
menores, asume y registra la decisión en el propio archivo:

| Decisión | Opciones habituales |
|---|---|
| Ubicación | `CHANGELOG.md` en la raíz (recomendado), `docs/`, o sección del README |
| Versión | SemVer (`0.x` antes de la primera estable) o fechas `AAAA.MM.DD` |
| Retrospectiva | Reconstruir versiones anteriores o empezar en la versión actual |
| Agrupación | Por tema, por hito, por fecha o por release |
| Fuentes | Conventional Commits, tags/releases, cambios archivados, issues |
| Consumo | Solo personas, o también una app que necesita un JSON/API |

Antes de decidir la ubicación, comprueba si ya existe otro archivo llamado
`changelog` con otro propósito. Si existiera, distínguelos: renombra el viejo o
aclara el alcance de cada uno en el encabezado.

## Procedimiento

Cada paso termina con una comprobación observable. No sigas al siguiente si falla.

### 1. Inspeccionar el repo (solo lectura)

1. Lee `README.md` y las reglas de agentes (`AGENTS.md`, `.cursorrules` o equivalente).
2. Identifica gestor de paquetes, comandos de prueba y construcción, y dónde vive
   el código de la app.
3. Busca documentación previa de cambios, versiones o lanzamientos para no duplicar.
4. Revisa las fuentes disponibles:
   - `git log --oneline --decorate`, `git tag --list` y mensajes Conventional Commits.
   - Si hay OpenSpec: `openspec list --json` y `openspec/changes/archive/`.
   - Si hay releases publicadas, sus notas.
5. Si la app se construye en un subdirectorio, verifica si el build tiene acceso a
   la raíz del repo. Si no, el artefacto derivado debe versionarse dentro del
   subdirectorio de la app, no generarse durante el build.

**Comprobación:** puedes nombrar la fuente de cada entrada y sabes si el build ve
la raíz del repo.

### 2. Definir el formato

Usa un subconjunto estricto de Keep a Changelog, fácil de validar:

```markdown
# Historial de cambios

## [0.1.0] - 2026-12-04

### Agregado
- Texto del cambio para quien usa el producto (`change: nombre-del-cambio`).

### Corregido
- Otro cambio sin referencia externa.
```

Reglas:

- Encabezado de versión: `## [<versión>] - <AAAA-MM-DD>`.
- Secciones permitidas: `Agregado`, `Cambiado`, `Corregido`, `Eliminado`, `Seguridad`.
- Un ítem por viñeta; puede continuar en líneas siguientes.
- Referencia opcional al final: `` (`change: id`) ``, `` (`commit: abc123`) `` o
  `` (`issue: 123`) ``. Adopta solo los marcadores que use el repo.
- Versiones descendentes, fechas no crecientes y sin duplicados.
- Cada ítem describe un resultado observable en una o dos líneas, en tercera
  persona, sin juicios de valor.
- Sección «Sin publicar» solo si el repo la quiere y el validador la ignora.

**Comprobación:** el Markdown propuesto pasa las reglas anteriores y el usuario
aprobó versión, idioma y agrupación.

### 3. Reconstruir las entradas

1. Enumera las unidades de origen: cambios archivados, tags o commits.
2. Ábrelas y extrae qué cambió de cara al usuario, no qué se planeó hacer.
3. Agrúpalas según la decisión tomada y asígnale fecha a cada versión.
4. Añade la referencia de origen a cada ítem.
5. Verifica cobertura: todas las unidades de origen aparecen al menos una vez.
   Si falta alguna, agrégala o explica por qué se excluye.
6. Si no hay historial previo, escribe solo la versión actual y indícalo.

**Comprobación:** el número de unidades de origen coincide con las referencias
encontradas en el Markdown.

### 4. Generar el artefacto derivado (solo si una app lo consume)

Escribe un generador sin dependencias, por ejemplo `scripts/changelog-to-json.mjs`
en Node o su equivalente en el lenguaje del repo. Debe:

- Leer el Markdown y validar encabezados, fechas, orden, duplicados, secciones e
  ítems con marcadores mal formados.
- Emitir un JSON con `schemaVersion` y una lista de versiones; cada versión con
  número, fecha, secciones e ítems con texto y referencia opcional.
- Ser determinista: sin fecha de generación, orden canónico de secciones,
  indentación fija y salto final. La misma entrada produce el mismo archivo.
- Escribir la salida dentro del directorio que realmente se empaqueta, por ejemplo
  `<raiz-app>/<ruta-fuente>/changelog.generated.json`.
- Ofrecer un modo `--check` que compare sin escribir y termine con error accionable
  si el archivo está desactualizado o falta una unidad de origen.
- Versionar el JSON generado si el build no puede leer el Markdown original.

Registra los comandos en el manifest del paquete, por ejemplo
`changelog:build` y `changelog:check`, y ejecuta el chequeo en CI o antes de
archivar un cambio.

**Comprobación:** dos generaciones consecutivas no cambian el archivo; el modo
`--check` falla al editar el Markdown sin regenerar.

### 5. Agregar la vista de novedades (solo si hay interfaz)

- Ruta propia, por ejemplo `/novedades`, con el historial de más reciente a más
  antiguo; cada versión muestra número, fecha, secciones e ítems.
- Encabezado con el título y la versión actual. En pantallas de listado, la acción
  «Volver» va a la derecha del encabezado, no junto a un contador.
- Entrada en el menú de usuario con el texto en negrita y un punto de «sin leer»
  cuando la última versión no se ha visto en ese dispositivo.
- Estado de leído en almacenamiento local, por dispositivo, con comparación
  numérica de versiones; se marca al abrir la vista.
- Sin petición a la API: el historial viaja en el bundle y funciona sin conexión.
- Mobile first: revisa 360 px y escritorio, sin desbordes horizontales. Usa
  encabezados semánticos, foco visible y controles por teclado.
- Estado vacío cuando no hay versiones.

**Comprobación:** la vista se ve en 360 px y escritorio, responde a Tab y Enter,
y muestra el historial con la red desactivada.

### 6. Documentar la convención

- Enlaza `CHANGELOG.md` desde el README y desde la tabla de documentación.
- En las reglas del repo, agrega: al cerrar un cambio o liberar, agregar la entrada,
  ejecutar el comando de regeneración y pasar el chequeo. No dupliques el README;
  enlaza la sección correspondiente.
- Explica los comandos y la vista en la documentación de la app o del frontend.
- Si renombraste un archivo, actualiza todas las referencias y busca enlaces rotos.

**Comprobación:** los comandos documentados existen y no quedan enlaces al nombre
anterior.

### 7. Verificar antes de darlo por terminado

- [ ] El comando de chequeo pasa y falla cuando el Markdown cambia sin regenerar.
- [ ] Todas las unidades de origen están referenciadas.
- [ ] Los comandos de tipos y build pasan si hay app.
- [ ] Revisión visual en 360 px y escritorio; sin desbordes, con foco visible.
- [ ] La vista funciona sin conexión si es PWA.
- [ ] No se agregaron dependencias ni carpetas sin aprobación.
- [ ] El historial está en español del repo y no contiene datos sensibles.

## Llevar la skill a otro repo

1. Copia solo `SKILL.md` a `.opencode/skills/changelog-generator/SKILL.md` del
   repositorio de destino, o a la carpeta de skills de la herramienta que uses.
2. Sustituye los marcadores `<...>` por rutas y comandos reales del destino.
3. Si el repo no usa OpenSpec, usa tags, releases o commits como fuente y adapta
   la comprobación de cobertura; omítela si no hay unidades verificables.
4. Si no hay interfaz, omite los pasos 4 y 5 y quédate con Markdown, comandos y
   documentación.
5. Si el historial se sirve por API, cambia solo el destino del generador; mantén
   las reglas de formato, validación y trazabilidad.
6. Si el repo de origen tiene un generador, cópialo como punto de partida y ajusta
   las rutas. No pegues rutas ni nombres de proyecto sin revisarlos.
7. Ejecuta la lista de verificación en el repo destino antes de publicar.

## Reglas finales

- Pregunta antes de agrupar, versionar o reconstruir si la evidencia es ambigua.
- No sobrescribas documentación existente sin leerla.
- No reemplaces el historial curado por un listado automático de commits.
- Mantén el artefacto derivado fuera de edición manual: regenera siempre desde el
  Markdown.
- Conserva la estructura y las convenciones del repo destino por encima de los
  ejemplos de esta guía.
