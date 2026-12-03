# ── Stage 1: construir el bundle de la PWA ──────────────────────────────
FROM node:22-bookworm-slim AS builder

# Corepack habilita la versión de pnpm declarada en packageManager sin instalar
# una versión global flotante.
ENV COREPACK_ENABLE_DOWNLOAD_PROMPT=0
RUN corepack enable && corepack prepare pnpm@12.3.4 --activate

WORKDIR /app

# Copiar manifests primero para aprovechar la caché de layer en Docker.
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
COPY tsconfig.json ./

# Instalar dependencias exactas desde el lockfile. La versión de pnpm queda
# fija por Corepack, por lo que no hace falta --frozen-lockfile si no hay
# workspace, pero se mantiene por consistencia con flujos de CI.
RUN pnpm install --frozen-lockfile

# Copiar el código fuente de la aplicación web y generar el bundle estático.
COPY . .

# PUBLIC_API_URL se inyecta en tiempo de build y queda expuesta en
# build/_app/env.js. No se pasan secretos ni credenciales al frontend.
ARG PUBLIC_API_URL
ENV PUBLIC_API_URL=${PUBLIC_API_URL}

RUN pnpm build

# ── Stage 2: servir con Nginx ────────────────────────────────────────────
FROM nginx:1.27-alpine AS runtime

# Copiar la configuración versionada de Nginx.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copiar sólo el resultado del stage de build. El resto del repo no va en la
# imagen de producción.
COPY --from=builder /app/build /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
