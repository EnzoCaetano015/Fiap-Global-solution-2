FROM node:24-alpine AS build
WORKDIR /app
COPY src/frontend/package.json src/frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY src/frontend/ ./
ENV VITE_API_URL=/api/v1
RUN npm run build
FROM caddy:2-alpine
COPY infra/docker/Caddyfile infra/docker/Caddyfile.public-ip infra/docker/app-routes.caddy /etc/caddy/
COPY --from=build /app/dist /srv
