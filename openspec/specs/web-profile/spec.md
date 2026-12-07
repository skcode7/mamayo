# web-profile Specification

## Purpose

Ofrecer onboarding y perfil editable, con historial de peso y métricas, y un menú de
usuario que centraliza las acciones del encabezado.

## Requirements

### Requirement: Onboarding

La PWA SHALL mostrar `/onboarding` después del login cuando el perfil no esté
completo. SHALL permitir importar COROS, editar los datos, confirmar peso y zonas,
elegir los días de la primera sincronización con default 20, y guardar el perfil.
Al confirmar, SHALL ejecutar la sincronización total con esos días.

#### Scenario: Primer acceso

- **WHEN** el usuario inicia sesión sin perfil
- **THEN** la app redirige a `/onboarding`
- **AND** no muestra el dashboard

#### Scenario: Importar COROS

- **WHEN** el usuario activa importar
- **THEN** se prellenan los datos disponibles
- **AND** puede editar antes de guardar

#### Scenario: Días de sincronización inicial

- **WHEN** el usuario revisa el onboarding
- **THEN** ve un campo de días con default 20
- **AND** puede ajustarlo entre 1 y 90 antes de guardar

#### Scenario: Guardar

- **WHEN** el usuario completa los datos mínimos y confirma
- **THEN** la app guarda el onboarding
- **AND** ejecuta la sincronización total con los días elegidos
- **AND** muestra el progreso antes de navegar al dashboard

#### Scenario: Fallo de la primera sincronización

- **WHEN** el onboarding se guarda pero la sincronización falla
- **THEN** el perfil queda completo y el usuario puede entrar al dashboard
- **AND** puede reintentar la sincronización desde el menú de usuario

#### Scenario: Sin COROS

- **WHEN** la importación falla
- **THEN** la app permite entrada manual
- **AND** muestra el error sin bloquear

#### Scenario: Onboarding ya hecho

- **WHEN** el perfil está completo
- **THEN** `/onboarding` redirige al dashboard

### Requirement: Página de perfil

La PWA SHALL exponer `/profile` organizado en cuatro tabs: **Datos**, **Peso**,
**Sueño-HRV-FC** y **Predicciones**. **Datos** SHALL incluir los datos editables, la
condición física, las zonas de FC y la sincronización con COROS. **Peso** SHALL mostrar
el historial y permitir agregar medidas de bioimpedancia. **Sueño-HRV-FC** SHALL mostrar
una grilla paginada del historial diario. **Predicciones** SHALL mostrar los tiempos
calculados por COROS.

#### Scenario: Editar datos

- **WHEN** el usuario guarda cambios válidos en **Datos**
- **THEN** la web envía `PATCH /profile`
- **AND** actualiza la vista sin recargar

#### Scenario: Sincronizar y aceptar

- **WHEN** el usuario activa **Sincronizar con COROS**, ubicado junto a **Guardar
  datos**
- **THEN** la web consulta el borrador y lo muestra debajo del formulario, junto al
  dato actual, campo por campo
- **AND** resume los valores reportados por COROS aunque no haya diferencias
- **AND** el usuario puede aceptar un campo o **Aceptar todo**
- **AND** solo los campos aceptados se aplican
- **AND** los campos descartados no cambian el perfil

#### Scenario: Registrar peso

- **WHEN** el usuario activa el ícono **+** en **Peso**
- **THEN** se abre el formulario de una nueva medida
- **AND** permite registrar peso, grasa, músculo, agua, hueso, grasa visceral, BMR,
  edad metabólica, proteína y notas
- **AND** al guardar actualiza el peso actual y el historial

#### Scenario: Historial de peso

- **WHEN** el usuario revisa **Peso**
- **THEN** ve las medidas ordenadas
- **AND** en móvil se muestran como tarjetas y en escritorio como tabla

#### Scenario: Historial de salud

- **WHEN** el usuario revisa **Sueño-HRV-FC**
- **THEN** ve 10 registros en una grilla
- **AND** el botón **Ver más** agrega los siguientes registros
- **AND** los días sin dato aparecen vacíos

#### Scenario: Predicciones

- **WHEN** existen snapshots con predicciones
- **THEN** el tab **Predicciones** muestra 5 km, 10 km, media maratón y maratón
- **AND** usa tarjetas en móvil y tabla en escritorio
- **AND** sin predicciones muestra un estado vacío que invita a sincronizar

#### Scenario: Zonas

- **WHEN** el usuario revisa sus zonas de FC
- **THEN** ve las zonas guardadas o la acción para calcularlas
- **AND** cada zona usa su color: azul, cian, verde, naranja y rojo
- **AND** no se inventan zonas sin FC máxima

### Requirement: Menú de usuario

El dashboard SHALL mostrar un ícono de usuario en la esquina superior derecha, junto
al selector 7/28/90. El menú SHALL ofrecer Sincronizar, Abrir COROS y Salir, y acceso
al perfil. La acción Sincronizar SHALL mostrar el resultado por ámbito, las
advertencias y los errores accionables que devuelve la API, sin atribuir a COROS una
falla de otra dependencia.

#### Scenario: Abrir menú

- **WHEN** el usuario activa el ícono
- **THEN** ve nickname o email y las acciones
- **AND** el selector de periodo permanece visible

#### Scenario: Sincronizar

- **WHEN** el usuario activa Sincronizar en el menú
- **THEN** se ejecuta la sincronización manual completa
- **AND** el menú se cierra al terminar

#### Scenario: Resultado por ámbito

- **WHEN** la sincronización termina completa o parcial
- **THEN** la web muestra el estado y los contadores de actividades, salud y planes
- **AND** señala el ámbito que falló y el mensaje seguro de la API

#### Scenario: Sincronización con advertencias

- **WHEN** un ámbito completa su trabajo principal pero omite el FIT por S3
- **THEN** la web muestra una advertencia y no un error
- **AND** indica que las actividades sí se actualizaron

#### Scenario: Error de sincronización

- **WHEN** la sincronización falla antes de ejecutar los ámbitos
- **THEN** la web muestra el mensaje accionable de la API
- **AND** no muestra un texto genérico que atribuya la falla a COROS
- **AND** permite reintentar

#### Scenario: Abrir COROS

- **WHEN** el usuario activa Abrir COROS
- **THEN** se abre COROS en una pestaña nueva
- **AND** se usa `rel="noopener noreferrer"`

#### Scenario: Salir

- **WHEN** el usuario activa Salir
- **THEN** se revoca la sesión
- **AND** vuelve a `/login`

#### Scenario: Acceso al perfil

- **WHEN** el usuario activa su nombre o “Perfil”
- **THEN** navega a `/profile`

#### Scenario: Acciones fuera del encabezado

- **WHEN** el dashboard se muestra
- **THEN** Sincronizar, Abrir COROS y Salir no están como botones sueltos
- **AND** viven en el menú de usuario
### Requirement: Diseño y accesibilidad

El menú y las páginas de perfil SHALL ser mobile-first, operables por teclado, con
foco visible y sin desbordes en 360 px.

#### Scenario: Menú móvil

- **WHEN** se abre en 360 px
- **THEN** el menú no se sale de la pantalla
- **AND** las acciones son alcanzables con Tab

#### Scenario: Formularios

- **WHEN** el usuario recorre onboarding o perfil con teclado
- **THEN** los campos y botones reciben foco visible
- **AND** los errores se anuncian

#### Scenario: Tabs y modal

- **WHEN** el usuario recorre los tabs o el formulario de nueva medida con teclado
- **THEN** los tabs exponen su estado con `aria-selected`
- **AND** el modal se puede cerrar con el botón visible y mantiene el foco dentro

### Requirement: Accesos del menú de usuario

El menú SHALL incluir un acceso a **Competencias** además de las acciones actuales. El
ítem **Novedades** SHALL usar el mismo peso tipográfico que los demás ítems, sin negrita.

#### Scenario: Competencias

- **WHEN** el usuario activa **Competencias**
- **THEN** navega a `/competitions`
- **AND** el menú se cierra

#### Scenario: Novedades

- **WHEN** el menú de usuario se muestra
- **THEN** **Novedades** no aparece en negrita
