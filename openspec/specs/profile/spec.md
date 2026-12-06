# profile Specification

## Purpose

Guardar el perfil único del dueño, importar lo disponible de COROS, mantener historial
de peso y condición física, y usarlo como contexto del análisis y la planificación.

## Requirements

### Requirement: Perfil único editable

La API SHALL exponer un perfil único con nickname, altura, fecha de nacimiento,
género, zona horaria, unidades, FC máxima, FC de reposo, zonas de FC y preferencias.
El email SHALL provenir de auth y no SHALL editarse desde el perfil.

#### Scenario: Perfil existente

- **WHEN** el usuario consulta su perfil
- **THEN** recibe los datos guardados
- **AND** el email coincide con el dueño autenticado

#### Scenario: Editar perfil

- **WHEN** el usuario cambia altura, peso, fecha de nacimiento, género, unidades o
  zonas
- **THEN** la API guarda los cambios
- **AND** conserva el historial anterior

#### Scenario: Perfil incompleto

- **WHEN** todavía no existe perfil
- **THEN** la API indica que el onboarding está pendiente
- **AND** no inventa datos personales

### Requirement: Importación desde COROS

La API SHALL consultar de `queryUserInfo` altura, peso, fecha de nacimiento, género y
nickname, y de `queryFitnessAssessmentOverview` VO2max, threshold pace y predicciones.
La consulta SHALL devolver un borrador sin modificar el perfil. La API SHALL aplicar
solo los campos aceptados explícitamente por el usuario. Los campos ausentes SHALL
quedar nulos y el usuario SHALL poder editarlos.

#### Scenario: Consulta completa

- **WHEN** COROS devuelve perfil y fitness
- **THEN** la API devuelve altura, peso, nacimiento, género, nickname, VO2max y
  threshold pace como borrador
- **AND** no modifica el perfil ni guarda snapshots todavía

#### Scenario: Aplicar campos aceptados

- **WHEN** el usuario acepta uno o más campos del borrador
- **THEN** la API actualiza solo esos campos
- **AND** aceptar el peso agrega una medición
- **AND** aceptar la condición física agrega un snapshot
- **AND** los campos descartados no cambian

#### Scenario: Campo ausente

- **WHEN** COROS no devuelve un campo
- **THEN** queda nulo
- **AND** no se inventa un valor

#### Scenario: COROS no conectado

- **WHEN** la importación falla
- **THEN** la API lo indica
- **AND** el onboarding permite continuar con entrada manual

### Requirement: Peso e historial

La API SHALL guardar mediciones de peso con fecha y SHALL devolver el historial
ordenado. La API SHALL aceptar además los datos de una báscula de bioimpedancia:
grasa corporal, masa muscular, agua corporal, masa ósea, grasa visceral, BMR, edad
metabólica y proteína. El perfil SHALL usar la última medición como peso actual.

#### Scenario: Registrar peso

- **WHEN** el usuario guarda un peso válido
- **THEN** se crea una medición con fecha
- **AND** el perfil muestra ese peso como actual

#### Scenario: Registrar bioimpedancia

- **WHEN** el usuario guarda una medida con composición corporal
- **THEN** se conservan todos los campos enviados
- **AND** los campos omitidos quedan nulos sin inventar valores

#### Scenario: Historial

- **WHEN** el usuario consulta el peso
- **THEN** recibe las mediciones ordenadas
- **AND** puede ver la evolución y la composición corporal

#### Scenario: Peso inválido

- **WHEN** el peso es cero o negativo
- **THEN** la API responde `422`

#### Scenario: Fecha local

- **WHEN** se registra un peso o snapshot desde COROS
- **THEN** la fecha se calcula con la zona horaria del perfil
- **AND** una sincronización nocturna en Guayaquil no se guarda con el día UTC
  siguiente

### Requirement: Condición física e historial

La API SHALL guardar snapshots de VO2max, threshold pace y predicciones, y SHALL
devolver el último valor y el historial. Los snapshots no SHALL sobrescribir los
anteriores.

#### Scenario: Snapshot nuevo

- **WHEN** se importa o registra una evaluación
- **THEN** se guarda con fecha y fuente
- **AND** el perfil muestra el último valor

#### Scenario: Historial de fitness

- **WHEN** el usuario consulta el historial
- **THEN** recibe los snapshots ordenados
- **AND** no se pierden los anteriores

### Requirement: Historial de sueño, HRV y FC de reposo

La API SHALL exponer el historial de sueño, HRV y FC de reposo desde `health_daily`,
con rango de fechas y sin inventar días faltantes.

#### Scenario: Datos disponibles

- **WHEN** existen días de salud sincronizados
- **THEN** el perfil muestra sueño, HRV y FC de reposo
- **AND** respeta el rango solicitado

#### Scenario: Día sin dato

- **WHEN** falta un día
- **THEN** se muestra como vacío
- **AND** no se interpola

#### Scenario: Historial paginado

- **WHEN** la PWA solicita el historial de salud con `offset` y `limit`
- **THEN** la API devuelve como máximo `limit` registros ordenados del más reciente al
  más antiguo
- **AND** indica el total y si quedan registros

### Requirement: Onboarding posterior al login

La PWA SHALL mostrar el onboarding cuando el perfil no esté completo. El onboarding
SHALL importar o pedir los datos básicos, confirmar peso y zonas, permitir definir el
objetivo semanal y marcar el perfil como completo.

#### Scenario: Primer acceso con perfil vacío

- **WHEN** el usuario inicia sesión y no existe perfil
- **THEN** se abre `/onboarding`
- **AND** no puede usar el dashboard hasta completar o guardar los datos mínimos

#### Scenario: Importar y confirmar

- **WHEN** el usuario importa COROS
- **THEN** revisa y edita los campos
- **AND** al guardar se crea el perfil y el primer peso

#### Scenario: Sin COROS

- **WHEN** COROS no está conectado
- **THEN** el onboarding permite completar el perfil a mano
- **AND** no bloquea por campos opcionales

#### Scenario: Onboarding completado

- **WHEN** el perfil ya está completo
- **THEN** el onboarding no vuelve a mostrarse
- **AND** el usuario va al dashboard

### Requirement: Zonas de FC y preferencias

El perfil SHALL guardar FC máxima, FC de reposo, zonas y preferencias. Las zonas SHALL
poder calcularse desde la FC máxima o editarse manualmente, sin inventar zonas si falta
la FC máxima.

#### Scenario: Calcular zonas

- **WHEN** existe FC máxima
- **THEN** la API puede proponer zonas
- **AND** el usuario puede ajustarlas antes de guardar

#### Scenario: Sin FC máxima

- **WHEN** falta la FC máxima
- **THEN** no se inventan zonas
- **AND** el perfil pide el dato o deja las zonas vacías

### Requirement: Preferencias de entrenamiento

El perfil SHALL guardar preferencias de entrenamiento: días disponibles, duración
máxima por sesión, equipo disponible, deportes preferidos y restricciones o notas no
médicas. Las preferencias SHALL poder editarse desde `/profile` y SHALL exponerse en
`GET /profile`.

#### Scenario: Guardar preferencias

- **WHEN** el usuario guarda días, duración, equipo y deportes
- **THEN** la API los conserva en el perfil
- **AND** los devuelve en la siguiente consulta

#### Scenario: Días disponibles

- **WHEN** el usuario selecciona días de la semana
- **THEN** se guardan sin duplicados
- **AND** la UI los muestra seleccionados al recargar

#### Scenario: Duración inválida

- **WHEN** el usuario indica una duración menor a 1 o mayor a 300 minutos
- **THEN** la API responde `422`
- **AND** no guarda un valor fuera de rango

#### Scenario: Preferencias vacías

- **WHEN** el perfil no tiene preferencias
- **THEN** la API devuelve una estructura vacía o nula
- **AND** la UI permite completarlas después

#### Scenario: Notas no médicas

- **WHEN** el usuario escribe una restricción o nota
- **THEN** se conserva como texto libre
- **AND** el sistema no la interpreta como diagnóstico médico
