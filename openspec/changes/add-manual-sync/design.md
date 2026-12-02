# Design

## Context

Para la beta pública la sincronización manual es suficiente. La app ya tiene:

- Sync de actividades con FIT y detalle.
- Sync de salud.
- Sync de planes y calendario.
- Botón de sync de actividades en `/activities`.

Lo que falta es una acción única que actualice todo y un próximo workout que no
repita una sesión completada. El caso real: el 2-dic estaba `Completed` en COROS y el
home seguía mostrándolo porque el plan local estaba viejo.

## Goals / Non-Goals

**Goals:**

- Ejecutar una sincronización manual completa.
- Mostrar resultado por ámbito.
- Excluir sesiones completadas del próximo workout actual.
- Reutilizar los servicios existentes.
- Mantener la beta simple, sin worker.

**Non-Goals:**

- Worker, cola o reglas horarias.
- Perfil, Configuración u onboarding.
- Auth.
- Cambios en el prompt, el modelo o la base de datos.

## Decisions

### Sincronización completa manual

Se agrega un servicio que ejecuta en orden:

1. Actividades con FIT y detalle.
2. Salud.
3. Planes y calendario.

Cada ámbito captura su propio error. La respuesta devuelve un bloque por ámbito con
estado y contadores. El conjunto queda `completed` si todos terminan, `partial` si
alguno falla y `failed` si no se ejecuta ninguno.

No hay cola: la petición espera el resultado. El botón queda deshabilitado mientras
corre y muestra “Sincronizando…”.

### Endpoint

```http
POST /sync/manual
```

Respuesta:

```json
{
  "status": "completed",
  "scopes": {
    "activities": {"status": "completed", "found": 5, "created": 2},
    "health": {"status": "completed", "found": 7},
    "plans": {"status": "completed", "found": 7}
  }
}
```

Los endpoints actuales de actividades, salud y planes se mantienen.

### UI

El dashboard agrega una acción **Sincronizar** en el encabezado, junto al selector de
periodo y a “Abrir COROS”. Al terminar recarga el resumen.

La acción de `/activities` sigue sincronizando solo actividades; no se toca en este
cambio. El dashboard es el punto de sincronización completa de la beta.

### Próximo workout

Se agrega un helper compartido para buscar la primera sesión:

- Desde una fecha.
- Opción de excluir `Completed`.
- Orden por fecha e id.

El dashboard usa `desde hoy, excluyendo completadas`.
El contexto actual del análisis usa la misma regla.
El contexto histórico del análisis sigue usando `después de la actividad, incluyendo
completadas`.

SQL seguro para estados nulos:

```text
status IS NULL OR status <> 'Completed'
```

### Manual y sin automatización

No se agrega Procrastinate, worker, tablas nuevas ni migración. La sincronización
ocurre solo cuando el usuario la solicita. El próximo workout puede quedar viejo si
el usuario no sincroniza; la acción manual es la responsable de actualizarlo.

## Risks / Trade-offs

- **La sync completa tarda** → el botón se deshabilita y muestra carga; el usuario
  puede seguir viendo el dashboard.
- **Fallo parcial** → se muestra el ámbito que falló y se conserva el resto.
- **Plan viejo** → el usuario debe sincronizar; el helper excluye completadas, pero no
  adivina estados.
- **Sin auth** → la beta sigue siendo personal; no se expone sin autenticación.
- **Doble clic** → estado de carga y bloqueo del botón.

## Migration Plan

Sin migración de base de datos. Se despliega el endpoint y la UI. Rollback: quitar el
botón y el endpoint; los endpoints por ámbito siguen funcionando.

## Open Questions

Ninguna.
