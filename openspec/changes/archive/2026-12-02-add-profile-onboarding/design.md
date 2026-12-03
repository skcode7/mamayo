# Design

## Context

Auth OTP ya funciona. Falta el perfil que da contexto al análisis. COROS expone:

- `queryUserInfo`: altura, peso, fecha de nacimiento, género y nickname. No expone
  email; el email del perfil sale de auth.
- `queryFitnessAssessmentOverview`: VO2max, running level, threshold pace y
  predicciones.

El dashboard tiene Sincronizar, Abrir COROS y Salir como botones sueltos. El usuario
pidió un ícono de usuario junto al selector de periodo con esas acciones.

## Goals / Non-Goals

**Goals:**

- Perfil único editable.
- Importación de COROS y entrada manual.
- Historial de peso y fitness.
- Historial de sueño, HRV y FC de reposo desde salud.
- Zonas de FC y preferencias.
- Onboarding después del login.
- Menú de usuario en el dashboard.

**Non-Goals:**

- Multiusuario.
- Cambiar auth, sesión o login.
- Generación de planes.
- Nuevas fuentes de datos.
- Gráficos avanzados o push.
- Editar el email de auth desde el perfil.

## Decisions

### Modelo

`user_profile` (una fila):

- `id`.
- `nickname`.
- `height_cm`.
- `birth_date`.
- `gender`.
- `timezone` (default `America/Guayaquil`).
- `units` (`metric` o `imperial`).
- `max_hr`, `resting_hr`.
- `hr_zones` JSON.
- `preferences` JSON.
- `onboarding_completed_at`.
- timestamps.

El email no se guarda en el perfil: se lee de `auth_config`/`AUTH_EMAIL` y es de solo
lectura.

`body_measurements`:

- `id`, `measured_on` (date), `weight_kg`, `body_fat_pct` opcional, `notes`,
  timestamps.
- Composición de báscula de bioimpedancia: `muscle_mass_kg`, `body_water_pct`,
  `bone_mass_kg`, `visceral_fat`, `bmr_kcal`, `metabolic_age`, `protein_pct`.
  Todos opcionales y en la migración `0017_body_composition`.
- El peso actual es la última medición.

`fitness_snapshots`:

- `id`, `captured_on` (date), `vo2max`, `running_level`,
  `threshold_pace_seconds_per_km`, `predictions` JSON, `source`, timestamps.

Sueño, HRV y FC de reposo se leen de `health_daily`; no se duplican.

### Importación de COROS

`POST /profile/import-coros` consulta `queryUserInfo` y
`queryFitnessAssessmentOverview` y devuelve un borrador:

- Altura, peso, nacimiento, género y nickname.
- VO2max, running level, threshold pace y predicciones.
- Campos ausentes en `null`.

No guarda automáticamente. El onboarding confirma y guarda. Si el usuario ya tiene
perfil, la PWA muestra cada valor del borrador junto al actual y el usuario acepta o
descarta campo por campo con `POST /profile/apply-import`. Aceptar el peso agrega una
medición; aceptar la condición física agrega un snapshot. Nada se pisa sin
confirmación.

### Onboarding

Después del login, el layout consulta el estado del perfil. Si no está completo,
redirige a `/onboarding`.

Pasos:

1. Importar COROS o continuar a mano.
2. Confirmar datos básicos: nickname, altura, nacimiento, género, zona horaria y
   unidades.
3. Peso y zonas: peso inicial, FC máxima y de reposo; calcular zonas si hay FC máxima.
4. Objetivo semanal de running usando el endpoint existente.
5. Guardar perfil, primer peso, snapshot de fitness y marcar onboarding completo.

Los campos mínimos son nickname, altura, nacimiento, género, zona horaria, unidades y
peso. Las zonas y el objetivo semanal pueden completarse después si faltan datos.

### Zonas de FC

Si hay `max_hr`, se proponen cinco zonas por porcentaje de FC máxima:

- Z1 50–60 %.
- Z2 60–70 %.
- Z3 70–80 %.
- Z4 80–90 %.
- Z5 90–100 %.

El usuario puede ajustar los límites. Sin `max_hr` no se inventan zonas.

### API

```http
GET   /profile
PATCH /profile
POST  /profile/import-coros
POST  /profile/apply-import
POST  /profile/onboarding
POST  /profile/weight
GET   /profile/weight
GET   /profile/health?offset=0&limit=10
GET   /profile/history?days=90
```

`GET /profile` devuelve el perfil y `onboarding_required`. `POST
/profile/apply-import` aplica solo los campos aceptados del borrador. `GET
/profile/health` pagina el historial de salud. `GET /profile/history` devuelve peso,
fitness, sueño, HRV y FC de reposo en el rango; los días sin dato quedan vacíos.

### UI de perfil

`/profile` se organiza en tabs:

- **Datos**:
  - Encabezado con nickname y email.
  - Formulario editable con **Guardar datos** y **Sincronizar con COROS** juntos.
  - El borrador de COROS se compara con el dato actual debajo del formulario y se
    acepta por campo o con **Aceptar todo**.
  - Zonas de FC con color por zona y snapshot de condición física.
- **Peso**:
  - Sin resumen de peso junto al título; la última medida encabeza el historial.
  - Acción **+** para abrir el modal de nueva medida.
  - Historial de peso y bioimpedancia: tarjetas de dos columnas en móvil y tabla en
    escritorio.
- **Sueño-HRV-FC**:
  - Grilla de 10 registros con **Ver más** para paginar.
  - Días sin dato vacíos, sin interpolar.
- **Predicciones**:
  - Tiempos de 5 km, 10 km, media maratón y maratón por snapshot.
  - Tarjetas en móvil y tabla en escritorio.

Se usan listas y tarjetas; no se agrega una librería de gráficos.

### Menú de usuario

En el dashboard, junto al selector 7/28/90:

- Ícono de usuario.
- Al abrirlo: nickname/email (enlace a `/profile`) y acciones:
  - Sincronizar.
  - Abrir COROS.
  - Salir.
- Sincronizar ejecuta `POST /sync/manual` y muestra carga/resultado.
- Abrir COROS usa `rel="noopener noreferrer"`.
- Salir revoca la sesión y vuelve a `/login`.
- Los botones sueltos de Sincronizar, Abrir COROS y Salir salen del encabezado.
- En 360 px el menú se ancla y no se desborda; en móvil puede ser un panel inferior.

### Layout y guard

El layout ya verifica auth. Después de autenticar, consulta el perfil. Si
`onboarding_required` y la ruta no es `/onboarding`, redirige. Si el perfil está
completo y el usuario entra a `/onboarding`, redirige al dashboard.

### Privacidad

El perfil es personal. No se expone en endpoints públicos. El email se muestra solo
al dueño autenticado. No se guardan notas médicas en este cambio.

## Risks / Trade-offs

- **Onboarding obligatorio** → solo se exigen campos mínimos; el resto puede
  completarse después.
- **COROS sin email** → se usa el email de auth; no se intenta adivinar.
- **Importación pisa ediciones** → la importación devuelve un borrador y el usuario
  confirma.
- **Zonas sin FC máxima** → quedan vacías y se piden después.
- **Historial grande** → límite de días y paginación simple.
- **Menú en móvil** → panel anclado con foco y cierre por teclado.
- **Sin gráficos** → listas y tarjetas; los gráficos llegan en otro cambio.

## Migration Plan

1. Crear `user_profile`, `body_measurements` y `fitness_snapshots`.
2. Desplegar API de perfil e importación.
3. Desplegar onboarding y `/profile`.
4. Revisar con datos reales de COROS.
5. Rollback: eliminar las tablas nuevas; el dashboard sigue funcionando sin perfil.

## Open Questions

Ninguna bloqueante. Los gráficos y los objetivos deportivos generales quedan para
cambios posteriores.
