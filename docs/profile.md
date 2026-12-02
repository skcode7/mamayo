# Perfil y onboarding

El perfil es único y pertenece al dueño autenticado. Da contexto al análisis y a la
futura generación de planes.

## Onboarding

Después del login, si el perfil no está completo, la PWA abre `/onboarding`:

1. Importar COROS o continuar a mano.
2. Confirmar nickname, altura, nacimiento, género, zona horaria y unidades.
3. Registrar peso, FC máxima y FC de reposo.
4. Definir el objetivo semanal de running.
5. Guardar y volver al dashboard.

La importación usa:

- `queryUserInfo`: altura, peso, fecha de nacimiento, género y nickname.
- `queryFitnessAssessmentOverview`: VO2max, running level, threshold pace y
  predicciones.

COROS no expone el email; el perfil muestra el email de auth como solo lectura.

## Perfil

Campos editables:

- Nickname.
- Altura.
- Fecha de nacimiento.
- Género.
- Zona horaria.
- Unidades.
- FC máxima y FC de reposo.
- Zonas de FC.
- Preferencias.

El peso actual es la última medición de `body_measurements`.

## Endpoints

```http
GET   /profile
PATCH /profile
POST  /profile/import-coros
POST  /profile/onboarding
POST  /profile/weight
GET   /profile/weight
GET   /profile/history?days=90
```

`GET /profile` devuelve `onboarding_required`. `GET /profile/history` devuelve peso,
fitness, sueño, HRV y FC de reposo en el rango. Los días sin dato quedan vacíos.

## Zonas de FC

Si hay FC máxima, se proponen cinco zonas:

| Zona | Porcentaje |
|---|---|
| Z1 | 50–60 % |
| Z2 | 60–70 % |
| Z3 | 70–80 % |
| Z4 | 80–90 % |
| Z5 | 90–100 % |

Sin FC máxima no se inventan zonas. El usuario puede ajustarlas.

## Historial

- Peso en `body_measurements`.
- Condición física en `fitness_snapshots`.
- Sueño, HRV y FC de reposo desde `health_daily`.

## Menú de usuario

El dashboard muestra un ícono junto al selector 7/28/90. El menú incluye:

- Nickname/email y acceso a `/profile`.
- **Sincronizar**: ejecuta la sincronización manual completa.
- **Abrir COROS**: abre el dashboard de COROS en una pestaña nueva.
- **Salir**: revoca la sesión y vuelve a `/login`.

Los botones sueltos de Sincronizar, Abrir COROS y Salir ya no viven en el encabezado.

## Datos y privacidad

El perfil no se expone en endpoints públicos y no se guardan notas médicas. El email
solo se muestra al dueño autenticado.
