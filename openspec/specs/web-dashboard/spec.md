# web-dashboard Specification

## Purpose
Ofrecer una PWA instalable que muestre el resumen deportivo del usuario en una pantalla principal clara, rápida y adaptable a móvil y escritorio.

## Requirements

### Requirement: Shell SPA e instalable

La aplicación SHALL ejecutarse como SPA estática, sin renderizado en servidor. SHALL
incluir manifest, iconos y service worker para poder instalarse en Chrome/Android.
El shell SHALL cargar sin conexión y los datos del resumen SHALL requerir red.

#### Scenario: Carga inicial

- **WHEN** el usuario abre la aplicación
- **THEN** se sirve el shell estático
- **AND** la navegación ocurre en el cliente sin recargar la página

#### Scenario: Instalación

- **WHEN** el navegador evalúa la aplicación
- **THEN** encuentra manifest, iconos y service worker válidos
- **AND** permite instalarla en la pantalla de inicio

#### Scenario: Sin conexión

- **WHEN** el usuario abre la aplicación sin red
- **THEN** el shell sigue disponible
- **AND** la pantalla indica que no hay conexión para cargar los datos

### Requirement: Periodo del resumen

La pantalla SHALL consultar `GET /dashboard/summary` al abrirse con un periodo
predeterminado de 7 días. SHALL permitir elegir 7, 28 o 90 días y SHALL volver a
consultar el resumen al cambiar la selección.

#### Scenario: Periodo predeterminado

- **WHEN** el usuario abre el dashboard
- **THEN** la aplicación consulta 7 días
- **AND** muestra el rango de fechas devuelto por la API

#### Scenario: Cambio de periodo

- **WHEN** el usuario elige 28 o 90 días
- **THEN** la aplicación consulta el nuevo periodo
- **AND** actualiza los totales y las listas sin recargar la página

#### Scenario: Periodo activo

- **WHEN** el usuario pulsa el periodo ya seleccionado
- **THEN** la aplicación vuelve a consultar ese periodo
- **AND** no cambia la selección

### Requirement: Secciones del dashboard

La pantalla SHALL mostrar dos grupos de métricas clave y las listas de actividades y
competencias recientes. La lista de actividades SHALL mostrar tres elementos y su
enlace “Ver todas” SHALL navegar a la ruta interna `/activities`. No SHALL mostrar el
desglose por deporte, el detalle de salud ni la sección de plan y próximas sesiones.
Los valores ausentes SHALL mostrarse con un marcador vacío, no como cero.

#### Scenario: Datos disponibles

- **WHEN** la API devuelve datos
- **THEN** cada sección muestra sus valores y listas
- **AND** las distancias, duraciones, ritmos y fechas se presentan en formato legible

#### Scenario: Métricas visibles

- **WHEN** la API devuelve datos
- **THEN** la pantalla muestra el primer grupo con actividades, distancia, duración y ritmo
- **AND** muestra el segundo grupo con próximo workout, sueño, VFC/HRV y distancia de running

#### Scenario: Actividades recientes

- **WHEN** la API devuelve más de tres actividades recientes
- **THEN** el dashboard muestra solo las tres más recientes
- **AND** “Ver todas” navega a `/activities`

#### Scenario: Secciones retiradas

- **WHEN** el usuario abre el dashboard
- **THEN** no aparecen las secciones “Por deporte”, “Salud” ni “Plan y próximas sesiones”

#### Scenario: Valores nulos

- **WHEN** un indicador no tiene dato
- **THEN** la interfaz muestra un marcador vacío
- **AND** no inventa un valor numérico

#### Scenario: Competencias recientes

- **WHEN** el usuario activa “Ver todas” en competencias
- **THEN** navega a la ruta interna `/competitions`

### Requirement: Estados de carga, error y vacío

La pantalla SHALL mostrar un estado de carga mientras espera la API, un mensaje de
error con acción de reintento si la consulta falla y un mensaje de base vacía cuando
no hay datos. Un error SHALL conservar el periodo seleccionado.

#### Scenario: Error de red

- **WHEN** la consulta falla por red, CORS o respuesta inválida
- **THEN** la pantalla muestra un mensaje de error comprensible
- **AND** ofrece reintentar la consulta

#### Scenario: Base sin datos

- **WHEN** la API responde con totales en cero y listas vacías
- **THEN** la pantalla explica que todavía no hay información
- **AND** no muestra un error

### Requirement: Diseño adaptable y accesible

La interfaz SHALL ser mobile-first y SHALL adaptarse a escritorio sin romper la
lectura. SHALL usar encabezados semánticos, contraste suficiente, foco visible y
controles operables por teclado.

#### Scenario: Pantalla móvil

- **WHEN** la aplicación se abre en un ancho de 360 px
- **THEN** las secciones se apilan y el contenido no se desborda horizontalmente

#### Scenario: Navegación por teclado

- **WHEN** el usuario recorre la pantalla con Tab
- **THEN** el selector de periodo y el botón de reintento reciben foco visible
- **AND** se pueden activar con el teclado

### Requirement: Configuración del cliente sin secretos

La aplicación SHALL obtener la URL de la API de una variable pública de build.
No SHALL incluir tokens, claves ni secretos en el bundle. Si la API no está
configurada o no responde, SHALL mostrar el error correspondiente.

#### Scenario: URL configurable

- **WHEN** se construye la aplicación con otra `PUBLIC_API_URL`
- **THEN** las peticiones usan esa URL
- **AND** el valor no contiene credenciales

#### Scenario: Bundle sin secretos

- **WHEN** se inspeccionan los archivos generados
- **THEN** no aparecen tokens de COROS, claves de cifrado ni credenciales S3

### Requirement: Métricas clave del periodo

El segundo grupo SHALL incluir el próximo workout planificado, el sueño promedio, la
VFC/HRV promedio y la distancia total de running del periodo. El sueño SHALL
resaltarse en rojo cuando sea menor a 7 horas y la VFC/HRV cuando sea menor a 50 ms.

#### Scenario: Próximo workout

- **WHEN** existen sesiones agendadas desde hoy
- **THEN** la tarjeta muestra la primera sesión con fecha y duración estimada
- **AND** si no hay sesiones muestra “Sin sesión planificada”

#### Scenario: Sueño bajo

- **WHEN** el sueño promedio del periodo es menor a 420 minutos
- **THEN** la tarjeta de sueño se muestra en rojo
- **AND** el valor se presenta en horas y minutos

#### Scenario: VFC baja

- **WHEN** la VFC/HRV promedio es menor a 50 ms
- **THEN** la tarjeta de VFC/HRV se muestra en rojo

#### Scenario: Distancia de running

- **WHEN** el periodo tiene actividades de running
- **THEN** la tarjeta suma solo las distancias de los deportes de running
- **AND** no incluye fuerza, gimnasio ni otras disciplinas

### Requirement: Atajos a COROS

La interfaz SHALL ofrecer atajos al dashboard y al calendario de COROS desde el menú
de usuario o desde las tarjetas correspondientes. Los atajos SHALL abrir en una
pestaña nueva con `rel="noopener noreferrer"`.

#### Scenario: Dashboard de COROS

- **WHEN** el usuario activa “Abrir COROS” en el menú de usuario
- **THEN** se abre `https://t.coros.com/admin/views/dash-board` en una pestaña nueva

#### Scenario: Calendario de COROS

- **WHEN** el usuario activa “Ver todos” en el próximo workout
- **THEN** se abre `https://t.coros.com/admin/views/schedule` en una pestaña nueva

### Requirement: Acciones flotantes

La pantalla SHALL mostrar dos acciones flotantes accesibles: grabar notas y entrar a
planificación con IA. En esta versión SHALL mostrar un mensaje de “Próximamente” y no
SHALL grabar audio, enviar datos ni iniciar una sesión de IA.

#### Scenario: Grabar notas

- **WHEN** el usuario activa la acción de notas
- **THEN** se muestra un mensaje de “Próximamente”
- **AND** no se solicita permiso de micrófono ni se envía información

#### Scenario: Planificación con IA

- **WHEN** el usuario activa la acción de planificación
- **THEN** se muestra un mensaje de “Próximamente”
- **AND** no se inicia ninguna conversación ni llamada a un proveedor de IA

#### Scenario: Acceso por teclado

- **WHEN** el usuario recorre la pantalla con Tab
- **THEN** ambas acciones reciben foco visible
- **AND** se pueden activar con Enter o Espacio

### Requirement: Objetivo semanal en el home

El home SHALL mostrar, sobre las tarjetas, el objetivo semanal de running, la
distancia acumulada de la semana actual, el porcentaje de avance y el resultado de la
semana anterior. SHALL permitir definir o cambiar el objetivo en kilómetros.

#### Scenario: Objetivo con progreso

- **WHEN** existe un objetivo y actividades de running en la semana
- **THEN** el home muestra acumulado, objetivo y porcentaje
- **AND** muestra la distancia de la semana anterior

#### Scenario: Objetivo sin actividades

- **WHEN** existe un objetivo pero no hay actividades esta semana
- **THEN** el acumulado es `0`
- **AND** el porcentaje es `0%`

#### Scenario: Sin objetivo

- **WHEN** no hay objetivo definido
- **THEN** el home muestra una acción para definirlo
- **AND** sigue mostrando el resultado de la semana anterior si existe

#### Scenario: Editar objetivo

- **WHEN** el usuario guarda un objetivo en kilómetros
- **THEN** la web lo envía en metros a la API
- **AND** actualiza el widget sin recargar la página

#### Scenario: Valor inválido

- **WHEN** el usuario intenta guardar cero o un valor negativo
- **THEN** la interfaz muestra un error de validación
- **AND** no envía la petición

### Requirement: Recarga desde el periodo activo

El dashboard SHALL recargar los datos locales cuando el usuario pulsa el periodo ya
seleccionado. No SHALL mostrar un botón separado de recarga ni sincronizar con COROS;
la sincronización manual SHALL vivir en `/activities`.

#### Scenario: Periodo activo

- **WHEN** el usuario pulsa el periodo que ya está seleccionado
- **THEN** la web vuelve a consultar `GET /dashboard/summary` con ese periodo
- **AND** no envía ninguna solicitud de sincronización a COROS

#### Scenario: Cambio de periodo

- **WHEN** el usuario elige otro periodo
- **THEN** la web actualiza la selección y consulta el resumen
- **AND** el nuevo periodo queda activo para recargar con otro toque

#### Scenario: Sin botón de recarga

- **WHEN** el usuario ve el encabezado del dashboard
- **THEN** no aparece un botón “Recargar” ni “Actualizar”
- **AND** el selector de periodo sigue disponible

#### Scenario: Sincronización desde actividades

- **WHEN** el usuario necesita traer actividades nuevas de COROS
- **THEN** el dashboard lo remite a `/activities`
- **AND** no ejecuta la sincronización desde el home

### Requirement: Encabezados de listas sin subtítulos redundantes

Las tarjetas de actividades y competencias recientes no SHALL mostrar el subtítulo
“Las últimas tres, aunque estén fuera del periodo”. SHALL conservar el título, los
elementos y la acción “Ver todas”.

#### Scenario: Lista de actividades

- **WHEN** el usuario abre el dashboard
- **THEN** la tarjeta de actividades muestra el título y la lista
- **AND** no muestra el subtítulo redundante

#### Scenario: Lista de competencias

- **WHEN** el usuario abre el dashboard
- **THEN** la tarjeta de competencias muestra el título y la lista
- **AND** no muestra el subtítulo redundante

#### Scenario: Enlaces conservados

- **WHEN** el usuario activa “Ver todas”
- **THEN** navega a `/activities` o `/competitions`
- **AND** la cantidad de elementos no cambia

### Requirement: Entrada de Novedades en el menú de usuario

El menú de usuario del dashboard SHALL incluir una entrada **Novedades** que navegue a
`/novedades`. La entrada SHALL mostrarse en negrita, SHALL conservar los atajos
existentes a COROS y al perfil, y SHALL ser operable por teclado como el resto de las
acciones del menú.

#### Scenario: Entrada visible

- **WHEN** el usuario abre el menú de usuario
- **THEN** ve la entrada “Novedades” en negrita
- **AND** conserva las entradas de perfil, sincronizar, abrir COROS y salir

#### Scenario: Navegación

- **WHEN** el usuario activa “Novedades”
- **THEN** el menú se cierra
- **AND** la aplicación navega a `/novedades`

#### Scenario: Acceso por teclado

- **WHEN** el usuario recorre el menú con Tab y activa la entrada con Enter
- **THEN** la entrada recibe foco visible
- **AND** navega a `/novedades`

#### Scenario: Indicador de cambio

- **WHEN** existe una versión del historial no vista en el dispositivo
- **THEN** la entrada muestra un indicador visible junto al texto
- **AND** el indicador no sustituye al texto “Novedades”
