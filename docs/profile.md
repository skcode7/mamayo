# Perfil y onboarding

El perfil es único y pertenece al dueño autenticado. Da contexto al análisis y a la
futura generación de planes.

## Onboarding

Después del login, si el perfil no está completo, la PWA abre `/onboarding`:

1. Importar COROS o continuar a mano.
2. Confirmar nickname, altura, nacimiento, género, zona horaria y unidades.
3. Registrar peso, FC máxima y FC de reposo.
4. Definir el objetivo semanal de running.
5. Elegir los días de la primera sincronización, con **20** por defecto.
6. Guardar, ejecutar la sincronización total y volver al dashboard.

Los días iniciales se usan solo en esa primera llamada y no se guardan. Si la
sincronización falla, el perfil queda completo y se puede reintentar o continuar al
dashboard. Las sincronizaciones manuales posteriores usan **5** días de lookback.
Estos defaults viven en constantes; moverlos a una tabla de parámetros queda para un
cambio posterior.

La importación usa:

- `queryUserInfo`: altura, peso, fecha de nacimiento, género y nickname.
- `queryEvoLab` (`section: "overview"`): VO2max, running level, threshold pace y
  predicciones.

COROS no expone el email; el perfil muestra el email de auth como solo lectura.

## Perfil

`/profile` organiza la información en cuatro tabs:

| Tab | Contenido |
|---|---|
| Datos | Datos personales editables, condición física y zonas de FC |
| Peso | Historial y medidas de bioimpedancia |
| Sueño-HRV-FC | Grilla de registros diarios con **Ver más** |
| Predicciones | Tiempos estimados por COROS para 5 km, 10 km, media y maratón |

Campos editables:

- Nickname.
- Altura.
- Fecha de nacimiento.
- Género.
- Zona horaria.
- Unidades.
- FC máxima y FC de reposo.
- Zonas de FC.
- Preferencias de entrenamiento (ver más abajo).

El peso actual es la última medición de `body_measurements`.

### Preferencias de entrenamiento

La tarjeta **Preferencias de entrenamiento** del tab **Datos** guarda cómo y cuándo
puedes entrenar. Sirven para proponer sesiones; **no son un diagnóstico médico** y la
app no interpreta las notas como tal.

| Campo | Regla |
|---|---|
| Días disponibles | Lista de días de 0 a 6 (0 = lunes, 6 = domingo), sin duplicados. Se guarda ordenada. |
| Duración máxima por sesión | Entero de 1 a 300 minutos. Vacío significa sin límite. |
| Equipo disponible | `gym`, `dumbbells`, `barbell`, `bands`, `bodyweight`, `treadmill`, `bike`. |
| Deportes preferidos | `running`, `strength`, `cycling`, `gym`. |
| Restricciones o notas | Texto libre, máximo 2000 caracteres. Se recortan los espacios; vacío se guarda como nulo. |

Sin preferencias, `training_preferences` es `null` y la tarjeta muestra un aviso para
completarlas cuando quieras. Guardar envía el objeto completo con `PATCH /profile`: cada
guardado reemplaza las preferencias anteriores. Las preferencias viven en la columna
`user_profile.training_preferences`, separada de `preferences`, para validar su contrato.

La generación de workouts usará estas preferencias en una fase posterior; si no están
completas, debe pedir completarlas o usar defaults explícitos.

### Sincronizar con COROS

El tab **Datos** siempre muestra **Sincronizar con COROS** junto a **Guardar datos**.
La consulta devuelve un borrador y la PWA lo presenta debajo del formulario, junto al
dato actual, campo por campo:

- Altura, nacimiento, género, nickname y peso.
- VO2max, running level y threshold pace.

El usuario puede aceptar un campo o **Aceptar todo**; recién ahí se aplica. Aceptar el
peso agrega una medición y aceptar la condición física agrega un snapshot. Los datos
descartados no modifican el perfil. El panel también resume lo que COROS reportó
(nickname, altura y peso) aunque no haya diferencias, para poder verificarlo.

### Peso y bioimpedancia

El tab **Peso** muestra el historial. El botón con ícono **+** abre el formulario de una
nueva medida con los campos de una báscula de bioimpedancia:

- Fecha y peso.
- Grasa corporal.
- Masa muscular.
- Agua corporal.
- Masa ósea.
- Grasa visceral.
- BMR.
- Edad metabólica.
- Proteína.
- Notas.

En móvil el historial se muestra como tarjetas de dos columnas; en escritorio, como
tabla. Las métricas sin dato no se inventan.

### Sueño, HRV y FC de reposo

La grilla carga 10 registros y el botón **Ver más** agrega los siguientes 10. Los días
sin dato quedan vacíos. Si no hay filas, el tab pide sincronizar desde el menú de
usuario.

### Predicciones

El tab muestra cada snapshot de condición física con las predicciones que COROS
calculó: 5 km, 10 km, media maratón y maratón. En móvil se usan tarjetas; en escritorio,
una tabla.

## Endpoints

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

`GET /profile` devuelve `onboarding_required` y `training_preferences`. `PATCH /profile`
acepta `training_preferences` con el contrato de arriba; un valor fuera de rango responde
`422` y no guarda nada. `POST /profile/apply-import` aplica solo
los campos aceptados del borrador de COROS. `GET /profile/health` pagina el historial
de salud; `GET /profile/history` devuelve peso, fitness, sueño, HRV y FC de reposo en
el rango. Los días sin dato quedan vacíos.

## Zonas de FC

Si hay FC máxima, se proponen cinco zonas:

| Zona | Porcentaje |
|---|---|
| Z1 | 50–60 % |
| Z2 | 60–70 % |
| Z3 | 70–80 % |
| Z4 | 80–90 % |
| Z5 | 90–100 % |

Sin FC máxima no se inventan zonas. El usuario puede ajustarlas. Las tarjetas usan un
color por zona: azul, cian, verde, naranja y rojo, de Z1 a Z5.

## Historial

- Peso y composición en `body_measurements`.
- Condición física en `fitness_snapshots`.
- Sueño, HRV y FC de reposo desde `health_daily`.

Las fechas de nuevas mediciones y snapshots se calculan con la zona horaria del perfil
(`America/Guayaquil` por defecto), no con la fecha UTC. Los timestamps de creación siguen
guardándose en UTC.

## Menú de usuario

Inicio muestra un ícono de usuario. El menú incluye:

- Nickname/email y acceso a `/profile`.
- **Novedades**: abre `/novedades`; el texto usa el mismo peso que los demás ítems.
- **Competencias**: abre `/competitions`.
- **Sincronizar**: ejecuta la sincronización manual completa.
- **Ajustes de IA**: abre `/settings/ai` para administrar los modelos. Ver
  [`docs/ai.md`](ai.md).
- **Abrir COROS**: abre el dashboard de COROS en una pestaña nueva.
- **Salir**: revoca la sesión y vuelve a `/login`.

Los botones sueltos de Sincronizar, Abrir COROS y Salir ya no viven en el encabezado.

## Datos y privacidad

El perfil no se expone en endpoints públicos y no se guardan notas médicas. El email
solo se muestra al dueño autenticado.
