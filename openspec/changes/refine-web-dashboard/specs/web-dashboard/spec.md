# Spec Delta

## MODIFIED Requirements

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

## ADDED Requirements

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

La interfaz SHALL ofrecer atajos al dashboard y al calendario de COROS. Los atajos
SHALL abrir en una pestaña nueva con `rel="noopener noreferrer"` y no SHALL requerir
una sesión propia de la plataforma.

#### Scenario: Dashboard de COROS

- **WHEN** el usuario activa el botón de COROS en el encabezado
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
