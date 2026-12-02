# Design

## Context

La sincronización actual es manual. El calendario local se queda viejo hasta que el
usuario sincroniza: el 2-dic seguía como `Not started` aunque COROS ya lo tenía como
`Completed`. El home y el análisis leen ese estado y muestran una sesión ya hecha.

No existe worker ni perfil. La app es de un solo usuario y todavía no tiene
autenticación.

## Goals / Non-Goals

**Goals:**

- Ejecutar sincronizaciones automáticas con un worker en cola.
- Configurar días y horas desde la app.
- Sincronizar actividades, salud y planes en cada ejecución.
- Evitar duplicados y solapamientos.
- Ofrecer Configuración desde un perfil mínimo.
- Mostrar el próximo workout no completado.
- Mantener la sincronización manual.

**Non-Goals:**

- Autenticación o multiusuario.
- Notificaciones push.
- Sincronización en segundo plano desde el navegador.
- Editar workouts en COROS.
- Cambiar el análisis, el prompt o el modelo de IA.
- Resolver detalles de ejercicios de fuerza que COROS no expone.

## Decisions

### Worker con Procrastinate

Se agrega `procrastinate` y un proceso `worker` con la misma imagen de la API. El
worker procesa una cola de sincronización con concurrencia 1.

El worker tiene una tarea periódica cada cinco minutos que:

1. Calcula las reglas vencidas en `America/Guayaquil`.
2. Crea una ocurrencia única por regla y horario.
3. Encola una tarea de sincronización completa.

Si Procrastinate no ofrece una tarea periódica estable en la versión elegida, el
mismo worker puede encolar un “tick” desde un bucle ligero; la decisión no cambia el
contrato externo.

### Reglas y ocurrencias

Tabla `sync_schedule`:

- `id`.
- `days`: `weekdays`, `weekends` o `daily`.
- `time`: hora local.
- `enabled`.
- `timezone`: por defecto `America/Guayaquil`.
- timestamps.

Tabla `sync_schedule_run`:

- `schedule_id`.
- `scheduled_for` en UTC.
- `status`: `queued`, `running`, `completed`, `failed`, `skipped`.
- `sync_run_id` opcional.
- unique `(schedule_id, scheduled_for)`.

La semilla crea:

- Lunes a viernes: 06:00 y 11:00.
- Sábado y domingo: 08:00, 09:00, 10:00 y 11:00.

### Sincronización completa

La tarea ejecuta, en orden y con resultados por ámbito:

1. Actividades con FIT y detalle de COROS.
2. Salud.
3. Planes y calendario.

Si un ámbito falla, se registra el error y se continúa con los siguientes. El estado
final es `completed` si todo salió, `partial` si algún ámbito falló y `failed` si no
se pudo ejecutar ninguno.

La sincronización manual reutiliza los endpoints actuales; Configuración ofrece una
acción “Sincronizar ahora” que ejecuta o encola la misma tarea completa.

### Exclusión mutua

La tarea toma un lock de PostgreSQL (`pg_try_advisory_lock`) antes de sincronizar. Si
no lo consigue, la ocurrencia queda `skipped` con un aviso. La sincronización manual
respeta el mismo lock.

### Próximo workout

Se crea un helper compartido para buscar la primera sesión:

- Home: desde hoy, excluyendo `Completed`.
- Análisis actual: desde hoy, excluyendo `Completed`.
- Análisis histórico: después de la actividad, incluyendo completadas, porque es
  lectura del pasado.

El estado se actualiza con la sincronización de planes; si el plan está viejo, el
helper no puede adivinar. La sincronización automática reduce esa ventana.

### Perfil y Configuración

Se agrega `/profile` con:

- Encabezado “Perfil”.
- Sección **Configuración**.
- Lista de reglas como tarjetas en móvil.
- Formulario para crear/editar: días, hora, activa.
- Acción “Sincronizar ahora”.
- Última ejecución, estado por ámbito y próximas ventanas.
- Enlace “Volver al dashboard”.

El dashboard agrega un enlace de perfil en el encabezado. No se inventan datos
personales ni medidas.

### API

```http
GET    /sync/schedules
POST   /sync/schedules
PATCH  /sync/schedules/{id}
DELETE /sync/schedules/{id}
GET    /sync/status
POST   /sync/run
```

`POST /sync/run` ejecuta o encola la sincronización completa. Los endpoints actuales
de actividades, salud y planes se mantienen.

### Zona horaria

Las reglas se guardan con hora local y zona `America/Guayaquil`. Las ocurrencias se
guardan en UTC. La UI muestra la hora local.

### Docker Compose

Se agrega un servicio `worker` con la misma imagen que la API y un comando distinto.
El worker depende de PostgreSQL y de las migraciones. No se ejecuta en el proceso web.

## Risks / Trade-offs

- **Complejidad de Procrastinate** → se limita a una cola y una tarea periódica;
  documentar el comando del worker y las migraciones.
- **Worker caído** → las ocurrencias quedan pendientes; al reiniciar, el worker las
  procesa o las marca vencidas.
- **Sincronización larga** → concurrencia 1 y lock; el usuario ve el estado.
- **Plan viejo** → la sincronización completa actualiza el estado; el helper excluye
  completadas, pero no inventa estados.
- **Reglas duplicadas** → unique por regla y horario; el tick repetido no duplica.
- **Zona horaria** → pruebas con hora local y UTC; no usar la hora del navegador.
- **Perfil vacío** → es intencional; solo Configuración en esta versión.
- **Sin autenticación** → la app sigue siendo personal/local; se documenta.

## Migration Plan

1. Agregar `procrastinate` y sus tablas.
2. Crear `sync_schedule` y `sync_schedule_run`; sembrar reglas por defecto.
3. Agregar worker a Docker Compose.
4. Desplegar API, worker y migraciones.
5. Verificar una ejecución manual y una automática.
6. Rollback: detener el worker, eliminar las tablas nuevas y volver a la
   sincronización manual. Las tablas de Procrastinate se pueden conservar o eliminar
   según el despliegue.

## Open Questions

Ninguna bloqueante. La versión exacta de Procrastinate se fija al implementar; si no
trae tarea periódica, se usa un tick ligero dentro del worker.
