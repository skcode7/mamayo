# Design

## Context

El dashboard actual ya consume `GET /dashboard/summary` y funciona como PWA. La
revisión pide una pantalla más concisa y accesos directos. La API no cambia: el
resumen ya incluye `by_sport`, `health.averages` y `training.upcoming`. Ver
`proposal.md` y las delta specs.

## Goals / Non-Goals

**Goals:**

- Reducir el dashboard a dos grupos de cuatro métricas y dos listas.
- Ofrecer atajos claros a COROS y una página interna de competencias.
- Dejar visibles, pero no funcionales, las acciones de notas e IA.

**Non-Goals:**

- Grabar audio, transcribir, enviar notas o ejecutar un coach de IA.
- Crear notas, planes o competencias desde la web.
- Cambiar la API, el esquema o las dependencias.
- Autenticación o sesión propia de la plataforma.

## Decisions

### Dos grupos de cuatro tarjetas

El primer grupo conserva actividades, distancia total, duración y ritmo promedio. El
segundo agrega próximo workout, sueño promedio, VFC/HRV promedio y distancia de
running. Se eliminan “Por deporte”, “Salud” y “Plan y próximas sesiones” para que el
dashboard sea una vista de un vistazo; el detalle queda en COROS o en la página de
competencias.

### Distancia de running calculada en el cliente

`GET /dashboard/summary` entrega `activities.by_sport` con `sport_type` y
`distance_meters`. La web suma los tipos de running (100–105) y muestra el total. No
se agrega un campo a la API porque el dato ya está disponible y el cálculo es de
presentación. Si en el futuro se necesita en otros clientes, se puede promover a la
API.

### Umbrales con señal no visual

Sueño menor a 420 minutos y VFC/HRV menor a 50 ms se muestran en rojo y además con
una etiqueta “Bajo”. El color por sí solo no comunica el estado a lectores de
pantalla o personas con daltonismo. Los valores nulos quedan como `—` y no se
consideran bajos.

### Próximo workout y atajos

Se usa `training.upcoming[0]` para la tarjeta. El enlace “Ver todos” apunta a
`https://t.coros.com/admin/views/schedule`. El botón del encabezado abre
`https://t.coros.com/admin/views/dash-board` y el de actividades recientes abre
`https://t.coros.com/admin/views/activities`. Todos usan `target="_blank"` y
`rel="noopener noreferrer"`.

### Página interna de competencias paginada

`/competitions` usa el cliente tipado para `GET /competitions?limit=20&offset=N`. La
página mantiene `items`, `total`, `loading`, `loadingMore` y los errores de la
primera página y de las siguientes. “Cargar más” y un `IntersectionObserver` sobre
un centinela al final de la tabla llaman a la misma función; un guard evita
solicitudes simultáneas y las filas se agregan por `id` para no duplicar. Al llegar
a `total` se oculta la acción y se deja de observar. El offset se toma de la
cantidad ya cargada, no de un contador independiente.

La API ya expone `limit`/`offset` en los endpoints de listado; no se agrega
paginación nueva en el backend. Las próximas tablas de la web (historial, salud)
deberán reutilizar este patrón en lugar de pedir todos los datos.

La tabla es semántica y tiene scroll horizontal en móvil; el encabezado y las filas
muestran fecha, competencia, disciplina, distancia, tiempo y ritmo.

### Acciones flotantes como entry points

Dos botones fijos abajo a la derecha: notas (micrófono) y planificación IA
(destellos). Al activarlos abren un diálogo accesible con “Próximamente” y una
explicación breve. No piden permiso de micrófono ni hacen peticiones. El contenido
principal recibe padding inferior para que los botones no tapen la última sección.

### Verificación

`pnpm check` y `pnpm build` para tipos y bundle. Playwright para comprobar hrefs,
la ruta `/competitions`, la paginación con “Cargar más” e infinite scrolling, los
umbrales, los estados y los mensajes de las acciones. No se agregan tests unitarios
de frontend en este cambio.

## Risks / Trade-offs

- **Supuestos de tipos de running (100–105)** → se documenta y se centraliza en una
  constante; si COROS agrega códigos, se actualiza en un solo lugar.
- **Enlaces externos dependen de COROS** → si cambian las URLs, se ajustan en
  constantes y tests.
- **Botones flotantes pueden tapar contenido** → padding inferior y diálogo con
  cierre por teclado.
- **“Cargar más” e infinite scrolling** → un guard de carga y offset por cantidad
  cargada evitan duplicados; el botón queda como respaldo del observer.
- **Umbrales clínicos percibidos** → se presentan como señal descriptiva, no
  diagnóstico; el detalle sigue en COROS.

## Migration Plan

No hay migraciones ni cambios de API. Se despliega el nuevo build de la web. El
rollback consiste en volver al commit anterior de `apps/web`.

## Open Questions

Ninguna.
