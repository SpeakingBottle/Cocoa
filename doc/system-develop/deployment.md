# 部署手册（最小通用 Docker Compose）

> 模板只提供从源码构建的最小四服务编排：MySQL 8、Redis 7、Spring Boot 后端、Nginx 前端。不含离线包、自动升级、回滚账本、备份调度或组织初始化。生产域名、TLS 终止、密钥托管、日志与监控由实际部署环境另行负责；仓库只保留占位示例。

## 1. 交付物

| 路径 | 作用 |
|---|---|
| `deploy/docker-compose.yml` | 项目名 `mousse`；四服务 `mousse-mysql/redis/backend/frontend`、健康检查、命名卷与内部网络 |
| `deploy/.env.example` | 环境变量名与占位值；真实 `.env` 不入库 |
| `deploy/config/application.yml` | 容器内只读外置配置，数据源/Redis/JWT/上传日志路径从环境变量取 |
| `deploy/backend/Dockerfile` | Maven + Temurin 17 多阶段构建 jar，运行时非 root 用户，curl 健康检查 |
| `deploy/frontend/Dockerfile`、`nginx.conf` | Node 22 构建静态资源，Nginx 1.26 托管 SPA、gzip/安全头/缓存、`/prod-api/` 反代 |
| `deploy/mysql/conf.d/client-charset.cnf` | MySQL 客户端/服务 utf8mb4 配置 |

前端 Nginx 只发布 80 到宿主 `${HTTP_BIND}:${HTTP_PORT}`（默认 `0.0.0.0:8088`）。MySQL、Redis、后端端口不发布到宿主，避免绕过 Nginx 直连后端或暴露数据库。

## 2. 配置与启动

```bash
cd deploy
cp .env.example .env
# 仅在本机编辑 .env：
#   MYSQL_ROOT_PASSWORD / MYSQL_PASSWORD / REDIS_PASSWORD / JWT_SECRET 必须替换为强随机值
#   MYSQL_DATABASE / MYSQL_USER 可选按项目调整，模板默认 mousse
#   HTTP_BIND / HTTP_PORT 按实际暴露面设置；对外网暴露前请加 TLS 反代与网络访问控制
docker compose up -d --build
docker compose ps
```

先确认 Docker daemon 可用；没有运行时只做静态校验：

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
```

`config` 通过只证明 YAML 插值与渲染有效，不等于镜像构建、容器健康或业务验收通过，汇报必须区分。

## 3. 首次初始化与启动顺序

1. `mousse-mysql` 用命名卷保存数据，首次建卷按挂载顺序执行 `backend/sql/ry_20260417.sql` → `quartz.sql` → `mousse_v0.1.0.sql`（初始化项目后第三份文件名随 slug 改名）。healthcheck 确认数据库可用。
2. `mousse-redis` 启用 AOF 与 `requirepass`，使用 `.env` 的 `REDIS_PASSWORD`，healthcheck 走认证 ping。
3. `mousse-backend` 等待 MySQL/Redis healthy，以非 root 用户运行；配置通过只读卷挂到 `/app/config/application.yml`，日志/上传目录在命名卷 `/home/mousse/logs`、`/home/mousse/uploadPath`。`DB_URL` 指向 `mousse-mysql:3306/<MYSQL_DATABASE>`，`REDIS_HOST=mousse-redis`，`JWT_SECRET` 由 Compose 注入；启动后 curl `/captchaImage` 200 为健康。
4. `mousse-frontend` 等待 backend healthy，Nginx 提供构建后的 SPA，未知前端路由回落 `/index.html`；`/prod-api/` 代理到 `mousse-backend:8080/` 并去掉前缀，保留 Host/真实 IP/协议头，超时 60s，上传 40m。

已有 MySQL 卷不会自动重跑初始化 SQL。修改 SQL 后要重建本地卷必须先确认数据可丢弃并取得授权；生产迁移不在模板范围，需独立版本增量与备份方案，禁止直接对已有数据卷执行清空。

## 4. 验证与排障

```bash
docker compose ps                         # 四服务应为 running/healthy（frontend 由 wget 探活）
docker compose logs --tail=100 mousse-mysql mousse-backend mousse-frontend
curl -i http://localhost:${HTTP_PORT:-8088}/                 # 前端首页
curl -i http://localhost:${HTTP_PORT:-8088}/prod-api/captchaImage   # 经 Nginx 去前缀反代到后端
```

- 后端不健康：看日志中数据库连接、Redis 口令、`JWT_SECRET` 是否与容器环境一致；不要用 `.env.example` 的占位强口令直接 `up`，先在 `.env` 替换。
- 页面 502：确认 backend healthy、Nginx `proxy_pass` 服务名与 Compose 服务名一致；修改服务名/项目 slug 时同步 `nginx.conf`、`deploy/config/application.yml` 默认主机与健康依赖。
- 登录后附件头像 404/403：检查 `/prod-api/profile/avatar/` 只读反代；其它 `/prod-api/profile/` 非头像路径应 403，后端的附件直链不得经 Nginx 变成公开可读。
- 数据库初始化失败：首次建卷日志会显示失败脚本；修正脚本后用全新一次性本地卷重建，保留原卷数据优先于图省事清卷。

## 5. 安全边界

- `.env`、带真实口令的环境文件、备份、日志、上传内容不入库；`deploy/.env.example` 只保留空值或 `__REPLACE__` 占位。不要将内置管理员 `B0001` 或示例人员 `B0002`–`B0004` 的公开初始口令原样暴露到公网，部署前必须改密或替换散列。
- 后端以非 root 运行；Dockerfile 使用固定基础镜像版本，依赖锁定 `npm ci`；Nginx 添加基础安全头与只读头像限制。上线公网需额外 TLS、WAF/限流、主机防火墙与密钥轮换策略。
- 仓库和 CI 不执行真实部署、不连接任何服务器；`doc/system-develop/go-live-checklist.md` 为维护者人工上线检查表。
