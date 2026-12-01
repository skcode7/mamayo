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
predeterminado de 28 días. SHALL permitir elegir 7, 28 o 90 días y SHALL volver a
consultar el resumen al cambiar la selección.

#### Scenario: Periodo predeterminado

- **WHEN** el usuario abre el dashboard
- **THEN** la aplicación consulta 28 días
- **AND** muestra el rango de fechas devuelto por la API

#### Scenario: Cambio de periodo

- **WHEN** el usuario elige 7 o 90 días
- **THEN** la aplicación consulta el nuevo periodo
- **AND** actualiza los totales y las listas sin recargar la página

### Requirement: Secciones del dashboard

La pantalla SHALL mostrar los totales de actividades, el desglose por deporte, las
actividades recientes, el último estado de salud y sus promedios, el plan activo con
las próximas sesiones y las competencias recientes. Los valores ausentes SHALL
mostrarse como un marcador vacío, no como cero.

#### Scenario: Datos disponibles

- **WHEN** la API devuelve datos
- **THEN** cada sección muestra sus valores y listas
- **AND** las distancias, duraciones, ritmos y fechas se presentan en formato legible

#### Scenario: Valores nulos

- **WHEN** un indicador no tiene dato
- **THEN** la interfaz muestra un marcador vacío
- **AND** no inventa un valor numérico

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
