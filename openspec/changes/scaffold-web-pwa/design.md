# Design

## Context

La API `GET /dashboard/summary` ya entrega el resumen y CORS permite
`http://localhost:5173`. No existe `apps/web/` ni una decisión de autenticación para
la PWA. El stack define SvelteKit SPA, `adapter-static`, Tailwind y PWA instalable.
Ver `proposal.md` y la delta spec.

## Goals / Non-Goals

**Goals:**

- Un scaffold mínimo y verificable con el dashboard funcionando contra la API real.
- Tipos de API generados, no escritos a mano.
- PWA instalable con shell offline y datos siempre frescos.
- Base visual reutilizable para las próximas pantallas.

**Non-Goals:**

- Autenticación, multiusuario o gestión de sesión.
- Escrituras offline, Dexie o cola de sincronización.
- Historial, calendario, gráficos, diario o coach.
- Bits UI y componentes interactivos avanzados; se incorporan cuando hagan falta.
- Dockerfile, nginx y despliegue en Coolify. Quedan para un cambio de despliegue.

## Decisions

### SvelteKit SPA con `adapter-static`

Se usa SvelteKit 2 + Svelte 5 + TypeScript, con `ssr = false` y `fallback:
index.html`. El dashboard es una vista autenticada de datos personales; no necesita
SEO ni renderizado en servidor. La alternativa de SSR agrega un servidor Node y
complejidad de sesión que no se justifican todavía.

### Tailwind CSS, sin biblioteca de componentes

Tailwind 4 con el plugin de Vite cubre el layout y los estados. No se agrega Bits UI
en este cambio porque el dashboard solo usa enlaces, botones y un selector nativos;
incorporarla sin componentes que la usen solo suma dependencias.

### Cliente tipado desde OpenAPI

Se usa `openapi-typescript` para generar `src/lib/api/schema.d.ts` desde
`http://localhost:8000/openapi.json` y `openapi-fetch` como cliente runtime. El
schema generado se commitea para que `pnpm build` no dependa de la API encendida; el
script `generate:api` permite regenerarlo. La alternativa de tipos manuales se
descartó por deriva silenciosa.

### Datos en red, sin caché de respuestas

El service worker precarga el shell y los assets estáticos, pero no cachea
`/dashboard/summary`: son datos personales y el dashboard prioriza frescura. Si no
hay red, se muestra el shell con un aviso de conexión. La alternativa de cachear la
última respuesta se puede evaluar más adelante con una política de privacidad
explícita.

### Estado local con runes

La página usa estado de Svelte 5 (`$state`, `$derived`, `$effect`) y una función de
carga. No se agrega una librería de estado ni TanStack Query para una sola vista.

### Estructura

```text
apps/web/
├── src/
│   ├── lib/
│   │   ├── api/          # cliente y schema generado
│   │   ├── components/   # tarjetas y secciones
│   │   └── format.ts     # distancias, tiempos, ritmos y fechas
│   ├── routes/
│   │   ├── +layout.svelte
│   │   ├── +layout.ts
│   │   └── +page.svelte
│   └── app.css
├── static/               # iconos y manifest base
├── package.json
├── svelte.config.js
├── vite.config.ts
└── tsconfig.json
```

### PWA

`vite-plugin-pwa` con `registerType: 'autoUpdate'`, manifest con nombre, colores e
iconos 192/512 y precache del app shell. No se implementan notificaciones push ni
Background Sync.

### Verificación

`pnpm check` valida tipos y Svelte; `pnpm build` valida el bundle estático y la
generación del service worker. La integración con la API se prueba en `pnpm dev`
contra los datos reales. No se agrega Playwright en este cambio.

## Risks / Trade-offs

- **PWA requiere HTTPS en producción** → en local funciona en `localhost`; el
  despliegue con TLS queda para el cambio de deploy.
- **CORS o API apagada** → estado de error visible con reintento y URL configurable.
- **Schema generado desactualizado** → script documentado y regeneración en cada
  cambio de contrato; una verificación automática puede agregarse después.
- **Datos personales en caché** → se evita cachear respuestas de la API.
- **Bundle inicial** → sin gráficos ni librerías de componentes; se mide con `pnpm
  build` y se difiere todo lo pesado.

## Migration Plan

No hay migraciones de datos. Se agrega `apps/web/` y la variable `PUBLIC_API_URL`.
El rollback consiste en retirar la carpeta y la variable; la API no cambia.

## Open Questions

Ninguna.
