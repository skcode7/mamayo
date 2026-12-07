# web-ai-settings Specification

## Purpose

Permitir administrar desde la PWA los modelos de IA que usan el análisis y los
procesos futuros, sin editar la base ni usar curl.

## Requirements

### Requirement: Página de ajustes de IA

La PWA SHALL exponer `/settings/ai` para listar, crear, editar, habilitar, marcar
default y eliminar configuraciones de IA. La página SHALL agrupar por `use_type` y
SHALL mostrar proveedor, modelo, nombre, estado y default. La clave de API NO SHALL
mostrarse ni editarse desde la PWA.

#### Scenario: Listar modelos

- **WHEN** el usuario abre `/settings/ai`
- **THEN** ve los modelos agrupados por tipo de uso
- **AND** distingue el default y los deshabilitados

#### Scenario: Crear o editar

- **WHEN** el usuario guarda un modelo válido
- **THEN** la PWA envía la configuración a la API
- **AND** actualiza la lista sin recargar

#### Scenario: Eliminar

- **WHEN** el usuario confirma eliminar un modelo
- **THEN** la PWA lo quita de la lista
- **AND** no permite eliminar sin confirmación

#### Scenario: Sin modelo default

- **WHEN** el usuario deja un `use_type` sin default
- **THEN** la página lo indica
- **AND** no inventa un modelo para ese proceso

### Requirement: Configuración de razonamiento y prompt

La página SHALL permitir editar `temperature`, `max_tokens`, `reasoning.effort` y
`prompt_append`. SHALL ofrecer `workout_generation` como tipo de uso y SHALL explicar
que ese proceso usa razonamiento bajo o medio.

#### Scenario: Configurar workout_generation

- **WHEN** el usuario crea o edita un modelo de `workout_generation`
- **THEN** puede elegir reasoning `low` o `medium`
- **AND** puede marcar ese modelo como default del proceso

#### Scenario: Ajuste inválido

- **WHEN** el usuario envía un valor inválido
- **THEN** la página muestra el error de la API
- **AND** conserva los valores del formulario

### Requirement: Acceso desde el menú de usuario

El menú de usuario SHALL incluir un acceso a **Ajustes de IA** y SHALL mantener las
acciones actuales de perfil, sincronización, COROS y salida.

#### Scenario: Abrir ajustes

- **WHEN** el usuario activa **Ajustes de IA**
- **THEN** navega a `/settings/ai`
- **AND** el menú se cierra

#### Scenario: Móvil

- **WHEN** la página se revisa en 360 px
- **THEN** los modelos y acciones son legibles y operables por teclado
- **AND** no hay desbordes horizontales

### Requirement: Creación única y razonamiento alto

La página SHALL ofrecer una sola acción **Agregar modelo** fuera del listado y NO SHALL
repetirla dentro de cada tipo de uso. El selector de razonamiento SHALL incluir `none`,
`low`, `medium` y `high`. El modal SHALL quedar centrado en escritorio y móvil.

#### Scenario: Agregar desde la cabecera

- **WHEN** el usuario activa **Agregar modelo**
- **THEN** se abre el formulario con el selector de tipo de uso
- **AND** no ve botones de agregar dentro de cada grupo

#### Scenario: Razonamiento alto

- **WHEN** el usuario abre el selector de razonamiento
- **THEN** puede elegir ninguno, bajo, medio o alto

#### Scenario: Modal centrado

- **WHEN** el modal se abre en escritorio
- **THEN** queda centrado en la ventana
- **AND** no queda pegado a una esquina
