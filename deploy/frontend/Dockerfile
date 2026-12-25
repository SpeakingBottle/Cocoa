# syntax=docker/dockerfile:1.7
# ---------------------------------------------------------------------------
# 慕斯前端镜像：Node 构建静态资源，Nginx 托管并反代 /prod-api/。
# 构建上下文为仓库根目录（见 deploy/docker-compose.yml）。
# ---------------------------------------------------------------------------
FROM node:22-alpine AS build
WORKDIR /app

COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY frontend/ ./
RUN npm run build:prod

FROM nginx:1.26-alpine AS runtime
COPY deploy/frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80
