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

### Requirement: Actualización de la PWA

La aplicación SHALL detectar una versión nueva del service worker y SHALL ofrecer una
acción explícita para actualizar sin seguir usando activos anteriores. El aviso SHALL
ser no bloqueante y NO SHALL recargar la pantalla sin consentimiento mientras haya un
formulario abierto.

#### Scenario: Nueva versión disponible

- **WHEN** se publica un build nuevo y el navegador detecta un service worker nuevo
- **THEN** la app muestra un aviso “Nueva versión disponible” con **Actualizar**
- **AND** no interrumpe el trabajo en curso

#### Scenario: Actualizar

- **WHEN** el usuario activa **Actualizar**
- **THEN** se activa el nuevo service worker y se recarga con los activos nuevos

#### Scenario: Sin versión nueva

- **WHEN** no hay un build nuevo
- **THEN** no se muestra el aviso de actualización

#### Scenario: Primera instalación

- **WHEN** la app se instala por primera vez
- **THEN** no se muestra el aviso de actualización

### Requirement: Inicio compacto

La pantalla inicial SHALL llamarse **Inicio**. SHALL mostrar el objetivo semanal, el
próximo workout, el ritmo promedio y el sueño promedio de los últimos 10 días, y una
tarjeta de última actividad con acceso al análisis. NO SHALL mostrar selectores 7/28/90,
texto “Periodo”, rango de fechas, tarjetas de actividades/distancia/duración/HRV/running
ni secciones de actividades o competencias recientes.

#### Scenario: Encabezado y sin selector

- **WHEN** el usuario abre la pantalla inicial
- **THEN** ve el título **Inicio**
- **AND** no ve los selectores 7/28/90 ni el texto “Periodo” con fechas

#### Scenario: Promedios de 10 días

- **WHEN** se cargan las métricas
- **THEN** el ritmo promedio y el sueño promedio usan los últimos 10 días
- **AND** la tarjeta de sueño indica ese periodo

#### Scenario: Tarjetas ocultas

- **WHEN** el usuario revisa Inicio
- **THEN** no ve las tarjetas de actividades, distancia, duración, HRV ni running
- **AND** ve el objetivo semanal, el próximo workout y la última actividad

#### Scenario: Última actividad

- **WHEN** existe una actividad reciente
- **THEN** la tarjeta muestra su deporte, fecha, distancia, duración y ritmo
- **AND** al activarla se abre el mismo diálogo de análisis del listado
- **AND** **Ver todas** navega al listado de actividades

#### Scenario: Sin actividad

- **WHEN** no hay actividades
- **THEN** la tarjeta muestra un estado vacío
- **AND** Inicio sigue disponible

#### Scenario: Actualizado

- **WHEN** el resumen ya se cargó
- **THEN** el texto “Actualizado…” aparece justo encima del footer

#### Scenario: Sin secciones recientes

- **WHEN** el usuario revisa Inicio
- **THEN** no ve las secciones de actividades ni competencias recientes
- **AND** Competencias está en el menú de usuario

#### Scenario: Menú en móvil

- **WHEN** Inicio se abre en 360 px
- **THEN** el icono del menú de usuario está en la esquina superior derecha

### Requirement: Tarjeta de sugerencia de workout

Inicio SHALL mostrar una tarjeta **Sugerencia de workout** cuando no haya una sesión
planificada para el día siguiente o cuando exista una sugerencia pendiente. La tarjeta
SHALL mostrar deporte, duración, fases y justificación, y SHALL ofrecer **Generar**,
**Regenerar**, **Aprobar** y **Descartar** según el estado. Al aprobar, la tarjeta SHALL
mostrar el estado aprobado, la sesión SHALL aparecer como próximo workout y NO SHALL
escribirse en COROS.

#### Scenario: Sin sugerencia

- **WHEN** no hay sesión planificada para mañana ni sugerencia guardada
- **THEN** la tarjeta ofrece **Generar sugerencia**
- **AND** explica que usará el perfil y el historial

#### Scenario: Generar

- **WHEN** el usuario activa **Generar sugerencia**
- **THEN** la tarjeta muestra carga y luego la propuesta con sus fases
- **AND** conserva el resto de Inicio

#### Scenario: Aprobar

- **WHEN** el usuario aprueba una sugerencia pendiente
- **THEN** la tarjeta muestra el estado aprobado
- **AND** la sesión creada aparece como próximo workout
- **AND** la sesión se distingue como generada por la app
- **AND** no escribe en COROS

#### Scenario: Descartar

- **WHEN** el usuario descarta una sugerencia pendiente
- **THEN** la tarjeta vuelve al estado sin sugerencia

#### Scenario: Ya hay sesión planificada

- **WHEN** existe una sesión planificada para mañana
- **THEN** Inicio muestra esa sesión como próximo workout
- **AND** no muestra la tarjeta de sugerencia

#### Scenario: Sin configuración

- **WHEN** falta el modelo de `workout_generation` o su clave
- **THEN** la tarjeta muestra un mensaje accionable con enlace a Ajustes de IA
- **AND** no inventa una propuesta

#### Scenario: Móvil y escritorio

- **WHEN** la tarjeta se revisa en 360 px y en escritorio
- **THEN** las fases y acciones son legibles y operables por teclado
- **AND** no hay desbordes horizontales
