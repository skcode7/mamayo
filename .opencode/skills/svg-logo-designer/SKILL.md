---
name: Diseñador de logos SVG
description: Crea y evalúa logos, iconos de app y piezas de identidad visual en SVG para Mamayo. Úsala cuando se pida diseñar o adaptar la marca, favicon, icono PWA, logo del home, variaciones o una galería de opciones.
---

# Diseñador de logos SVG

Guía adaptada de [SVG Logo Designer](https://www.skills.sh/rknall/claude-skills/svg-logo-designer)
al contexto, la paleta y las convenciones de Mamayo. No es una copia genérica:
asume el repo, el producto y el flujo de aprobación de este proyecto.

## Cuándo usarla

Actívala cuando se pida:

- Crear o adaptar el logo del home, un icono de app, favicon o icono PWA.
- Explorar variaciones de marca o una galería de opciones para evaluar.
- Producir SVG, PNG, `.ico`, maskable o apple-touch para web y mobile.
- Revisar coherencia visual de una pieza existente.

## Antes de diseñar

1. Leer `README.md` y `AGENTS.md`.
2. Revisar `apps/web/src/app.css`, `apps/web/static/favicon.svg`,
   `apps/web/static/manifest.webmanifest` y el encabezado de
   `apps/web/src/routes/+page.svelte`.
3. Confirmar la paleta y el estado actual de la marca. No inventar colores.
4. Revisar las referencias locales si existen: `info/running.jpg` (silueta de
   corredor) e `info/m.png` (trazo redondeado). No están versionadas. Si la
   referencia es de terceros, confirmar derechos antes de usarla en producción.
5. No copiar contenido de `info/` a archivos versionados, logs ni respuestas:
   puede contener credenciales.

## Contexto de marca

- **Producto:** Mamayo, plataforma personal de inteligencia deportiva y
  bienestar. Running como disciplina principal; fuerza de primera clase.
- **Personalidad:** disciplina, temple, calma, esfuerzo sostenido. Estoicismo
  como referencia, sin caer en lo solemne ni en lo guerrero.
- **Tono visual:** minimalista, trazos limpios, pocos elementos, buena lectura
  a tamaño pequeño.
- **Idioma:** español de Ecuador; tuteo, no voseo.

## Sistema visual

| Rol | Color |
|---|---|
| Negro Mamayo | `#0f172a` (coincide con el `theme-color` actual) |
| Blanco | `#ffffff` |
| Naranja | `#f54a01` |

- El naranja es acento, no fondo principal.
- Sin degradados, sombras, texturas ni efectos.
- Iconos: lienzo 512 × 512, fondo redondeado `rx="112"`, trazos de 24 a 40 px,
  extremos y uniones redondeadas.
- Contenido de iconos dentro de la zona segura: escalar al 82 % para maskable.
- Logos: marca en 512 × 512; lockup horizontal de 960 × 320; wordmark en
  mayúsculas, con tracking amplio y la tipografía del sistema.
- Entregar versión clara y oscura cuando la pieza vaya a usarse en ambos fondos.

## Flujo de trabajo

### 1. Brief

Definir en una frase: qué pieza es, qué debe comunicar, dónde se usa y qué
restricción tiene. Si falta información, proponer una interpretación razonable
y dejarla explícita; no bloquear el trabajo por detalles menores.

### 2. Conceptos

Explorar **tres direcciones distintas** como mínimo. Para cada una:

- Metáfora visual y por qué tiene sentido para Mamayo.
- Boceto en SVG o descripción precisa de la geometría.
- Ventajas y límites de la idea.

Evitar tres variaciones del mismo concepto disfrazadas de opciones.

### 3. Layouts

Producir, según el caso:

- Marca cuadrada (icono o símbolo).
- Lockup horizontal (marca + `MAMAYO`).
- Versión clara y oscura.
- Si es icono: normal, maskable y apple-touch.

### 4. Construcción SVG

- Usar `viewBox`, nunca dimensiones fijas en píxeles.
- Dibujar con `path`, `circle`, `rect`; evitar imágenes rasterizadas.
- Definir colores una vez y reutilizarlos; no abusar de `<style>` global.
- Usar `fill="none"`, `stroke-linecap="round"` y `stroke-linejoin="round"` en
  trazos.
- Incluir `role="img"`, `<title>` y `<desc>`.
- Mantener IDs únicos si el SVG se va a incrustar varias veces en una página.
- Comentar solo lo que no sea evidente.

### 5. Verificación

Antes de dar una pieza por terminada:

- Renderizar a 512, 192, 64, 32 y 16 px.
- Revisar en fondo claro y oscuro.
- Comprobar que el icono se lee a 32 px y no se convierte en una mancha.
- Verificar contraste y que el naranja no pierda legibilidad.
- Abrir la galería a 360 px y a escritorio; revisar foco, jerarquía y espaciado.
- Validar que el XML esté bien formado.
- Revisar que el contenido quede dentro de la zona segura del maskable.

### 6. Entrega

Guardar en `out/identidad-visual/` (ignorado por Git):

```text
out/identidad-visual/
├── index.html
├── README.md
├── iconos/
│   ├── 01-zancada/
│   │   ├── zancada-oscuro.svg
│   │   ├── zancada-claro.svg
│   │   ├── zancada-oscuro.ico
│   │   ├── zancada-oscuro-512.png
│   │   ├── zancada-maskable-oscuro.svg
│   │   └── ...
│   └── 02-cronometro/
│       └── ...
└── logo-home/
    ├── 01-montana/
    │   ├── marca-claro.svg
    │   ├── marca-oscuro.svg
    │   ├── lockup-claro.svg
    │   └── lockup-oscuro.svg
    └── 02-cercana/
        └── ...
```

Nombrar con slug en minúsculas y guiones: `01-zancada`, `02-cronometro`,
`01-montana`, `02-cercana`.

La entrega debe incluir una galería `index.html` con:

- Paleta y criterio de diseño.
- Las opciones agrupadas por tipo.
- La pieza a tamaño real y a 32/16 px.
- Versión alterna clara/oscura.
- Enlaces a SVG, ICO y lockups.
- Una sección de siguiente paso: qué falta decidir e integrar.

## Exportación

Verificar que `magick` esté disponible antes de prometer exports. Para PNG:

```bash
magick -background none pieza.svg -resize 512x512 -depth 8 pieza-512.png
```

Para ICO multitamaño:

```bash
magick pieza-16.png pieza-24.png pieza-32.png pieza-48.png \
  pieza-64.png pieza-128.png pieza-256.png pieza.ico
```

Para maskable, usar una variante con fondo cuadrado a sangre y el contenido
escalado al 82 %. Para apple-touch, renderizar esa misma variante a 180 px
porque iOS no admite transparencia.

## Integración

No tocar `apps/web/` hasta que la elección esté aprobada. Cuando se apruebe:

| Archivo | Cambio |
|---|---|
| `apps/web/static/favicon.svg` | Reemplazar por el SVG elegido. |
| `apps/web/static/manifest.webmanifest` | Apuntar 192, 512 y maskable. |
| `apps/web/src/app.html` | Mantener `link` y `theme-color`. |
| `apps/web/src/routes/+page.svelte` | Usar la marca o el lockup en el encabezado. |
| `apps/web/static/` | Agregar PNG/ICO definitivos. |

Preservar el resto de la configuración y no mezclar la integración visual con
cambios funcionales.

## Checklist de calidad

- [ ] La idea se entiende sin explicación.
- [ ] Se lee a 32 px y a 16 px.
- [ ] Usa solo la paleta aprobada.
- [ ] Tiene versión clara y oscura cuando corresponde.
- [ ] No depende de una fuente externa para el símbolo.
- [ ] El SVG está bien formado y es accesible.
- [ ] La galería se ve bien a 360 px y en escritorio.
- [ ] Los exports existen y abren correctamente.
- [ ] Nada de `out/` ni de `info/` quedó versionado.

## No hacer

- No inventar un sistema de color nuevo ni mezclar azules, verdes o morados.
- No usar degradados, sombras, biseles ni efectos de moda.
- No entregar solo un PNG: la fuente debe ser SVG.
- No reemplazar assets de producción sin aprobación.
- No copiar iconos de terceros ni usar emojis como marca.
- No llenar la galería de opciones redundantes: tres direcciones claras valen
  más que diez variaciones menores.

## Origen

Adaptada de la skill **SVG Logo Designer** de
[rknall/claude-skills](https://github.com/rknall/claude-skills), con el flujo de
aprobación, la paleta y las convenciones de entrega de Mamayo.
