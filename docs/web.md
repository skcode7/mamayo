# Web

PWA en SvelteKit que muestra el resumen deportivo de `GET /dashboard/summary`.
Es la primera pantalla de la plataforma; el resto de las rutas se agregan en cambios
posteriores.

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

El schema `src/lib/api/schema.d.ts` se commitea. Regenerarlo cuando cambie el
contrato de la API:

```bash
# con la API levantada
pnpm generate:api
```

## Dashboard

- Periodo predeterminado: 28 días.
- Selector: 7, 28 o 90 días.
- Secciones: actividades y desglose por deporte, actividades recientes, salud y
  promedios, plan activo y próximas sesiones, competencias recientes.
- Estados: carga, error con reintento, base vacía y sin conexión.
- Los valores nulos se muestran con `—`, no como cero.

Los datos se piden en cada consulta. No se cachean respuestas de la API porque son
datos personales y el dashboard prioriza frescura.

## PWA

El service worker precarga el shell y los assets estáticos. El manifest incluye
iconos de 192 y 512 px. Para probar la instalación:

1. Abrir `http://localhost:5173` en Chrome.
2. Usar el ícono de instalar de la barra de direcciones.
3. Confirmar que la app abre en modo standalone.

Chrome permite PWA en `localhost`; en producción se requiere HTTPS. El aviso de
sin conexión usa el estado del navegador y no bloquea el shell.

## Alcance

Incluido:

- Dashboard de solo lectura.
- SPA estática y PWA instalable.
- Cliente tipado desde OpenAPI.

Fuera de este cambio:

- Autenticación, multiusuario y gestión de sesión.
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
