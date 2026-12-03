# web-brand Specification

## Purpose

Mantener una identidad visual aprobada y versionada para Mamayo, con iconos coherentes
en navegador, PWA y menú de usuario, y una skill que guíe futuras piezas de marca.

## Requirements

### Requirement: Activos de marca versionados

La PWA SHALL versionar el set aprobado `01-zancada` en
`apps/web/static/brand/zancada/`, con variantes clara y oscura en SVG, ICO, PNG de
16/32/64/192/512, apple-touch de 180 y maskable de 512. Los archivos de
`out/identidad-visual/` NO SHALL versionarse.

#### Scenario: Set disponible

- **WHEN** se revisa `apps/web/static/brand/zancada/`
- **THEN** están las variantes clara y oscura aprobadas
- **AND** los formatos y tamaños necesarios para navegador, PWA y apple-touch existen

#### Scenario: Fuente fuera de Git

- **WHEN** se revisa el índice de Git
- **THEN** ningún archivo de `out/identidad-visual/` está versionado
- **AND** la documentación indica que `out/` es la fuente local de trabajo

### Requirement: Iconos de navegador e instalación

La aplicación SHALL declarar un favicon SVG y un favicon ICO, un apple-touch-icon y un
manifest con iconos de 192, 512 y maskable de 512. Los iconos de instalación SHALL usar
la variante clara y el maskable SHALL respetar la zona segura.

#### Scenario: Pestaña del navegador

- **WHEN** el usuario abre la PWA
- **THEN** la pestaña muestra el favicon zancada
- **AND** existe un ICO de respaldo para navegadores sin SVG

#### Scenario: Instalación PWA

- **WHEN** el navegador evalúa el manifest
- **THEN** encuentra iconos de 192, 512 y maskable de 512
- **AND** el icono maskable conserva el contenido dentro de la zona segura

#### Scenario: iOS

- **WHEN** el usuario agrega la PWA a la pantalla de inicio en iOS
- **THEN** se usa el apple-touch-icon de 180 px sin transparencia

### Requirement: Marca en el menú de usuario

El botón del menú de usuario SHALL mostrar la variante oscura de zancada. SHALL
conservar `aria-label`, `aria-expanded`, foco visible y tamaño táctil, y NO SHALL usar
un icono genérico de persona ni un SVG inline sin versionar.

#### Scenario: Menú cerrado

- **WHEN** el usuario ve el botón del menú
- **THEN** reconoce la marca zancada oscura
- **AND** el botón sigue siendo operable por teclado y tiene etiqueta accesible

#### Scenario: Menú abierto

- **WHEN** el usuario abre el menú
- **THEN** la marca no se deforma ni se sale del botón
- **AND** las acciones Sincronizar, Abrir COROS y Salir siguen visibles

#### Scenario: Móvil y escritorio

- **WHEN** el dashboard se revisa en 360 px y en escritorio
- **THEN** la marca se lee con nitidez
- **AND** no hay desbordes ni cambios de jerarquía en el encabezado

### Requirement: Skill y documentación de identidad

El repositorio SHALL incluir la skill `.opencode/skills/svg-logo-designer/SKILL.md` y
SHALL referenciarla en el README. La documentación SHALL explicar la fuente de los
iconos, la elección clara/oscura y la regla de no versionar `out/`.

#### Scenario: Contribución de marca

- **WHEN** una persona busca cómo crear o adaptar una pieza de identidad
- **THEN** encuentra la skill enlazada desde el README
- **AND** la skill describe paleta, formatos, exportación e integración

#### Scenario: Documentación de iconos

- **WHEN** se revisa la documentación web
- **THEN** se identifica qué variante usa el favicon, cuál usa la PWA y cuál el menú
- **AND** se recuerda que `out/` no se versiona
