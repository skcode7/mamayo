# Mamayo Web

PWA en SvelteKit que muestra el resumen deportivo y el listado de competencias.
Consume la API de Mamayo y no guarda datos personales en caché.

## Requisitos

- Node.js 22+
- pnpm 12+
- API levantada en `http://localhost:8000`

## Desarrollo

```bash
cd apps/web
pnpm install
pnpm dev
```

Abrir `http://localhost:5173`.

La API se configura con `PUBLIC_API_URL`; si no está definida, se usa
`http://localhost:8000`. Copiar `.env.example` a `.env` para cambiarla.

## Scripts

| Comando | Uso |
|---|---|
| `pnpm dev` | Servidor de desarrollo en `:5173` |
| `pnpm build` | Build estático en `build/` con service worker |
| `pnpm preview` | Sirve el build en `:5173` |
| `pnpm check` | Valida tipos y componentes Svelte |
| `pnpm generate:api` | Regenera `src/lib/api/schema.d.ts` desde la API |

El schema generado se commitea: el build no necesita la API encendida. Regenerarlo
cuando cambie el contrato.

## Estructura

```text
src/
├── lib/
│   ├── api/          # cliente openapi-fetch y schema generado
│   ├── components/   # tarjetas, secciones, acciones y filas
│   ├── dashboard.ts  # URLs de COROS, tipos de running y umbrales
│   └── format.ts     # distancias, tiempos, ritmos y fechas
└── routes/
    ├── +layout.svelte
    ├── +layout.ts
    ├── +page.svelte              # dashboard
    ├── activities/+page.svelte   # tabla paginada
    └── competitions/+page.svelte # tabla paginada
```

## Dashboard, actividades y competencias

El dashboard abre con el periodo de 7 días y muestra el objetivo semanal sobre las
tarjetas, dos grupos de cuatro métricas, tres actividades recientes y tres
competencias recientes. Los enlaces a
COROS abren en una pestaña nueva; las listas internas navegan a `/activities` y
`/competitions`. Pulsar el periodo activo vuelve a consultar la API local; no
sincroniza con COROS. La acción **Sincronizar** ejecuta `POST /sync/manual?days=5` y
actualiza actividades, salud y planes. La primera sincronización del onboarding usa
los días elegidos, 20 por defecto. El próximo workout excluye sesiones completadas.

El widget de objetivo semanal muestra acumulado, objetivo, porcentaje, barra y semana
anterior. “Definir objetivo” abre un formulario en kilómetros y guarda en metros vía
`PUT /goals/weekly-running`. Las semanas van de lunes a domingo en UTC. En móvil, el
botón es un icono de Flaticon UIcons; la atribución está en el footer.

Ambas tablas usan paginación de servidor (`limit`/`offset`), “Cargar más” e infinite
scrolling. En móvil se muestran como cards de 2–3 columnas sin scroll horizontal.
Las páginas se acumulan sin duplicados y se detienen al llegar al total.

`/activities` incluye una acción **Sincronizar** en el encabezado. Llama a
`POST /integrations/coros/sync?days=7&include_fit=true`, se deshabilita mientras corre
y recarga la primera página al terminar. Muestra un aviso con las actividades
encontradas, nuevas, actualizadas y los FIT descargados; si falla, conserva el listado
y muestra el error de la API. Solo sincroniza actividades.

Cada fila incluye acciones para editar, eliminar, agregar notas y analizar con IA.
Editar abre un formulario y guarda con `PATCH`; eliminar pide confirmación y hace un
borrado lógico. Notas abre un diálogo para alta, edición y borrado de texto; Análisis
IA muestra el último resultado y permite generar otro.

El análisis usa el modelo de texto default de `ai_model_config`. En local requiere
`OPENROUTER_API_KEY` en `.env`. Ver [`docs/ai.md`](../../docs/ai.md).

## PWA

`@vite-pwa/sveltekit` genera el manifest, los iconos y un service worker que
precachea el shell. El dashboard pide los datos a la API en cada consulta; si no hay
red, muestra un aviso y el shell sigue disponible. No se cachean respuestas de la
API.

Los iconos salen de `static/brand/zancada/`. El favicon, apple-touch y la PWA usan la
variante clara; el menú de usuario usa la oscura. `out/identidad-visual/` es la fuente
local y no se versiona.

El service worker solo se registra en build de producción. Para probar la
instalación:

```bash
pnpm build
pnpm preview
```

Abrir `http://localhost:5173` en Chrome (permite PWA en localhost) o usar HTTPS en
producción.

## Alcance actual

- Dashboard de lectura, objetivo semanal y tablas paginadas de actividades y
  competencias.
- Sincronización manual de actividades desde el listado y sincronización completa desde el dashboard.
- Edición y borrado lógico de actividades migradas.
- Notas de texto y análisis con IA.
- Auth OTP con sesión de 30 días; sin multiusuario.
- Perfil con tabs de datos, peso, salud y predicciones; menú de usuario en el
  dashboard.
- Sin alta manual/externa, restauración, audio, transcripción, imágenes, historial
  visible de objetivos, escrituras offline, Dexie, gráficos ni push.
- Sin Dockerfile/nginx; el despliegue se agrega en un cambio posterior.
