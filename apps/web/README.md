# Mamayo Web

PWA en SvelteKit que muestra el resumen deportivo. Consume la API de Mamayo y no
guarda datos personales en caché.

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
│   ├── components/   # tarjetas, secciones y filas
│   └── format.ts     # distancias, tiempos, ritmos y fechas
└── routes/
    ├── +layout.svelte
    ├── +layout.ts
    └── +page.svelte  # dashboard
```

## PWA

`@vite-pwa/sveltekit` genera el manifest, los iconos y un service worker que
precachea el shell. El dashboard pide los datos a la API en cada consulta; si no hay
red, muestra un aviso y el shell sigue disponible. No se cachean respuestas de la
API.

El service worker solo se registra en build de producción. Para probar la
instalación:

```bash
pnpm build
pnpm preview
```

Abrir `http://localhost:5173` en Chrome (permite PWA en localhost) o usar HTTPS en
producción.

## Alcance actual

- Solo dashboard de lectura.
- Sin autenticación ni multiusuario.
- Sin escrituras offline, Dexie, historial, gráficos ni push.
- Sin Dockerfile/nginx; el despliegue se agrega en un cambio posterior.
