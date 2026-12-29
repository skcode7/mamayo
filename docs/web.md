# Web

PWA en SvelteKit que muestra el resumen deportivo, actividades, competencias y el
seguimiento de sesiones planificadas frente a las registradas.

## Requisitos

- Node.js 22 o superior.
- pnpm 12 o superior.
- API levantada en `http://localhost:8000`.

## Puesta en marcha

```bash
cd apps/web
pnpm install
pnpm dev
```

Abrir `http://localhost:5173`.

La API debe permitir el origen de la PWA. En local, `CORS_ORIGINS` incluye
`http://localhost:5173` por defecto.

## Variables

| Variable | Uso | Valor local |
|---|---|---|
| `PUBLIC_API_URL` | URL base de la API | `http://localhost:8000` |

Si no se define, el cliente usa `http://localhost:8000`. Para cambiarla:

```bash
cd apps/web
cp .env.example .env
# editar PUBLIC_API_URL
```

Es una variable pública de build: no debe contener tokens ni credenciales.

## Scripts

| Comando | Uso |
|---|---|
| `pnpm dev` | Servidor de desarrollo en `:5173` |
| `pnpm build` | Build estático en `build/` |
| `pnpm preview` | Sirve el build en `:5173` |
| `pnpm check` | Valida tipos y componentes Svelte |
| `pnpm generate:api` | Regenera los tipos desde el OpenAPI |
| `pnpm changelog:build` | Regenera el JSON del historial desde `CHANGELOG.md` |
| `pnpm changelog:check` | Falla si el JSON quedó desactualizado o falta un change archivado |

El schema `src/lib/api/schema.d.ts` se commitea. Regenerarlo cuando cambie el
contrato de la API:

```bash
# con la API levantada
pnpm generate:api
```

## Acceso

La PWA usa `/login` para autenticarse con un OTP enviado por NoPass.me:

- Si la instancia no tiene dueño, pide email y token de bootstrap.
- Si ya tiene dueño, envía el código al email configurado.
- Al validar, la API deja una cookie HttpOnly de 30 días.
- El layout consulta `/auth/status` y `/profile`; redirige a `/login?next=...` sin
  sesión y a `/onboarding` si el perfil está incompleto.
- El **menú de usuario** del dashboard ofrece perfil, salir y las acciones de COROS.

Ver [`docs/auth.md`](auth.md) y [`docs/profile.md`](profile.md).

## Inicio

- Título **Inicio**; sin selector 7/28/90 ni texto “Periodo” con fechas.
- El resumen se pide con 10 días. Ritmo promedio y sueño promedio usan ese periodo.
- Tarjetas: objetivo semanal, ritmo promedio, sueño promedio, próximo workout y última
  actividad.
- La superficie principal de **Última actividad** abre el mismo modal de análisis del
  listado mediante `/activities?analysis=<id>`; **Ver todas** va a `/activities` como
  acción independiente.
- La tarjeta **Seguimiento de sesiones** abre `/training-schedule` al tocarla, hacer
  clic o activarla con teclado.
- Cuando no hay una propuesta guardada, la superficie de **Sugerencia de workout**
  genera una propuesta al tocarla, hacer clic o activarla con teclado; con una propuesta
  pendiente, **Aprobar**, **Descartar** y **Regenerar** siguen siendo acciones separadas.
- Las vistas internas que permiten regresar a Inicio usan el enlace **Volver a inicio**
  con destino `/`.
- No hay tarjetas de actividades, distancia, duración, HRV ni running, ni secciones de
  actividades o competencias recientes.
- Competencias está en el menú de usuario.
- Estados: carga, error con reintento, base vacía y sin conexión.
- Los valores nulos se muestran con `—`, no como cero.
- **Sincronizar**, dentro del menú de usuario, ejecuta `POST /sync/manual?days=5`,
  actualiza actividades, salud y planes y recarga el resumen. Muestra el resultado por
  ámbito, incluido el que falló y su mensaje seguro. Si solo se omite el FIT por S3,
  muestra una advertencia y no un error de COROS. La primera sincronización del
  onboarding usa los días elegidos, 20 por defecto.
- El menú abre Perfil, Novedades, Competencias, Ajustes de IA, COROS y cierra sesión.
- El próximo workout excluye sesiones `Completed`; si la de hoy ya se hizo, muestra la
  siguiente pendiente.
- El texto “Actualizado…” aparece justo encima del footer.

Los atajos abren COROS o los listados internos:

| Acción | Destino |
|---|---|
| Abrir COROS | `https://t.coros.com/admin/views/dash-board` |
| Ver todos (próximo workout) | `https://t.coros.com/admin/views/schedule` |
| Seguimiento de sesiones | `/training-schedule` |
| Ver todas (última actividad) | `/activities` |
| Competencias | `/competitions` |

Los datos se piden en cada consulta. No se cachean respuestas de la API porque son
datos personales y la pantalla prioriza frescura.

## Objetivo semanal

Sobre las tarjetas, el home muestra el objetivo semanal de running:

- Acumulado de la semana actual vs objetivo, porcentaje y barra de progreso.
- Resultado de la semana anterior.
- Acción “Definir objetivo” o “Editar objetivo” que abre un formulario en kilómetros.
- Si no hay objetivo, muestra “Sin objetivo definido” y la acción para crearlo.

Al guardar, la web convierte kilómetros a metros y hace `PUT
/goals/weekly-running`; actualiza el widget sin recargar la página. Un valor menor o
igual a cero se rechaza antes de enviar. Las semanas van de lunes a domingo en la zona horaria del perfil.
En móvil, el botón de definir/editar es un icono de Flaticon UIcons, con atribución
en el footer. Ver [`docs/goals.md`](goals.md).

## Competencias

`/competitions` muestra una tabla de solo lectura con fecha, competencia, disciplina,
distancia, tiempo y ritmo. En móvil se reemplaza por cards de dos columnas (fecha y
ritmo) con el nombre como título. Usa paginación de servidor con `GET
/competitions?limit=20&offset=N`:

- Al abrir solicita la primera página.
- “Cargar más” e infinite scrolling piden la siguiente página.
- Las filas se acumulan sin duplicados.
- Al llegar al total se oculta “Cargar más” y se detiene el observer.
- Si falla una página adicional, se conservan las filas y se ofrece reintentar.

La API ya expone `limit` y `offset` en los endpoints de listado. Las próximas tablas
de la web deben reutilizar este patrón y no pedir todos los datos de una vez.

## Actividades

`/activities` muestra una tabla de solo lectura de las actividades migradas, con
fecha, deporte, distancia, duración, ritmo, FC y si tiene FIT. En móvil usa cards con
el deporte como título y tres columnas (fecha, distancia y ritmo). Usa paginación de
servidor con `GET /activities?limit=20&offset=N`, “Cargar más” e infinite scrolling
con la misma mecánica que competencias.

### Sincronización manual

El encabezado de `/activities` incluye **Sincronizar**. Al activarlo envía
`POST /integrations/coros/sync?days=7&include_fit=true`, muestra “Sincronizando…” y
deshabilita el botón mientras corre. Al terminar recarga la primera página y muestra
cuántas actividades se encontraron, crearon y actualizaron, los FIT descargados y todas
las advertencias, incluidas las de cuota o FIT omitido. Una advertencia se presenta en
ámbar y conserva el listado; no se confunde con un error. Si falla, conserva el listado
y muestra el mensaje accionable de la API: COROS no conectado, MCP caído, S3/FIT o error
inesperado. Solo sincroniza actividades; salud y planes quedan para cambios
posteriores. Sin conexión no envía la petición.

Cada fila tiene cuatro acciones:

- **Editar:** abre un formulario con deporte, ubicación, fecha, distancia, duración,
  FC, calorías y series. Al guardar se marca `manual_override` y el sync no pisa los
  cambios.
- **Eliminar:** pide confirmación y hace un borrado lógico; la actividad deja de
  aparecer y el sync no la revive.
- **Agregar notas:** abre un diálogo con las notas de la actividad; permite alta con
  tipo intención o retroalimentación, edición y borrado de texto.
- **Análisis IA:** abre un diálogo con el último análisis, el detalle adaptativo de la
  sesión y la retroalimentación de la sesión. Permite generar o regenerar con el modelo
  default.

### Detalle de la sesión

El diálogo de análisis usa `GET /activities/{id}/session-detail` y muestra según el
deporte:

- **Fuerza:** tabla de ejercicios con retroalimentación por ejercicio.
- **Running, trail y ciclismo:** fases del workout planificado (calentamiento, 7k, 3k,
  enfriamiento) o laps medidos si no hay plan, con objetivo, distancia, tiempo, ritmo o
  velocidad y FC. Cada fila tiene su nota.
- **Gym cardio:** resumen de FC, barras por zona y detalle por minuto. No muestra
  distancia ni ritmo si el FIT no los trae.

En móvil se usan tarjetas de dos columnas; en escritorio, tablas. Los errores de carga
se muestran con **Reintentar** sin cerrar el diálogo. El detalle por minuto se muestra en
la hora local del navegador. **Cerrar** y **Generar/Regenerar análisis** están en una
fila al final; la retroalimentación general se guarda al salir del campo. Ver
[`docs/session-detail.md`](session-detail.md).

El alta manual y la restauración de eliminadas quedan para cambios posteriores. El
análisis usa el modelo de texto default y requiere `OPENROUTER_API_KEY`. Ver
[`docs/activity-notes.md`](activity-notes.md) y [`docs/ai.md`](ai.md).

## Seguimiento de sesiones

`/training-schedule` consulta `GET /training-schedule` para el rango elegido y muestra
cada sesión en una tarjeta. Por defecto consulta desde 14 días atrás hasta 30 días
adelante. La vista presenta duración y distancia planificadas y realizadas cuando los
datos existen; las diferencias solo aparecen cuando hay ambos valores. El detalle por
fases se despliega únicamente cuando la API dispone de fases utilizables y medidas
compatibles. Las sesiones sin actividad se muestran como **Pendiente de asociación**,
no como incumplidas.

El selector obtiene actividades activas con `GET /activities`, filtra por deporte
compatible y permite cargar más páginas del historial. **Vincular actividad** guarda
una asociación manual 1:1, incluso si la fecha es distinta; si ya existe un vínculo
manual en otra sesión, se presenta el conflicto que devuelve la API. **Quitar vínculo**
pide confirmación, conserva ambos registros y evita que esa sesión vuelva a asociarse
automáticamente de inmediato. La vista ofrece reintento ante errores, estados de carga,
vacío y sin conexión, y se puede operar con teclado.

## Actualización de la PWA

La app comprueba si hay un service worker nuevo al abrir, al volver a la pestaña y cada
cinco minutos. Si hay una versión nueva, muestra un aviso no bloqueante con
**Actualizar**; no recarga sola para no interrumpir un formulario abierto. El registro
usa `updateViaCache: 'none'` para que el navegador revalide `sw.js`.

## Novedades

`/novedades` muestra el historial versionado del producto. La fuente única es
`CHANGELOG.md`, en la raíz del repositorio; la PWA consume
`src/lib/changelog.generated.json`, que se versiona y viaja en el bundle.

- El JSON se regenera con `pnpm changelog:build` y se verifica con
  `pnpm changelog:check`.
- La verificación falla si el JSON quedó desactualizado o si un change de
  `openspec/changes/archive/` no aparece en el historial.
- El menú de usuario muestra **Novedades** con el mismo peso que los demás ítems y un
  punto naranja cuando la última versión no se ha visto en ese dispositivo.
- La vista muestra hasta cinco versiones por página con **Anterior/Siguiente** y un
  contador de página.
- El estado de leído vive en `localStorage` (`mamayo.changelog.lastSeen`); no se
  sincroniza entre dispositivos.
- Como el JSON va en el bundle, la vista funciona sin conexión y no consulta la API.

## PWA

El service worker precarga el shell y los assets estáticos. El manifest incluye
iconos de 192, 512 y maskable de 512 px. La identidad visual usa el set `01-zancada`
versionado en `apps/web/static/brand/zancada/`: el favicon, apple-touch y la PWA usan
la variante clara; el menú de usuario usa la oscura. `out/identidad-visual/` es la
fuente local de trabajo y no se versiona.

Para probar la instalación:

1. Abrir `http://localhost:5173` en Chrome.
2. Usar el ícono de instalar de la barra de direcciones.
3. Confirmar que la app abre en modo standalone.

Chrome permite PWA en `localhost`; en producción se requiere HTTPS. El aviso de
sin conexión usa el estado del navegador y no bloquea el shell.

## Alcance

Incluido:

- Inicio compacto de solo lectura.
- Objetivo semanal de running con progreso y semana anterior.
- Tablas paginadas de competencias y actividades con infinite scrolling.
- Seguimiento planificado/realizado en `/training-schedule` con vínculos manuales.
- Sincronización manual de actividades desde el listado y sincronización completa desde el dashboard.
- Edición y borrado lógico de actividades migradas.
- Notas de texto y análisis con IA en actividades.
- Configuración de proveedor/modelo con OpenRouter como adaptador inicial.
- Auth OTP con sesión de 30 días.
- Perfil con onboarding, tabs de datos, peso y salud.
- Preferencias de entrenamiento en `/profile` ([`docs/profile.md`](profile.md)).
- Ajustes de IA en `/settings/ai` ([`docs/ai.md`](ai.md)).
- SPA estática y PWA instalable.
- Cliente tipado desde OpenAPI.

Fuera de este cambio:

- Multiusuario.
- Alta manual de actividades y restauración de eliminadas.
- Audio, transcripción, imágenes y procesamiento asíncrono de IA.
- Historial, calendario, diario, gráficos y coach.
- Escrituras offline, Dexie, cola de sincronización y push.
- Dockerfile, nginx y despliegue en Coolify.

## Problemas frecuentes

| Síntoma | Causa probable |
|---|---|
| Error de conexión con la API | API apagada o `PUBLIC_API_URL` incorrecta |
| Error de CORS | El origen no está en `CORS_ORIGINS` |
| El service worker no se actualiza | Probar `pnpm build && pnpm preview`, no `pnpm dev` |
| La instalación PWA no aparece | Usar `localhost` o HTTPS |
