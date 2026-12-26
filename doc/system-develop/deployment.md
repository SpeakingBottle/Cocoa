# 部署手册

> 本文件是部署的唯一权威入口：初始化时问什么、答案保存在哪里、Compose 如何配置启动、如何验证与排障、哪些安全/备份边界不能省略。模板不提供离线包、自动升级、回滚账本、备份调度或组织初始化脚本，也不声称已替任何项目上过线。

## 1. 先分清发布、部署与验证

版本阶段的固定顺序是：**人工复核 → 全面审查 → 系统部署 → 版本归档 → 版本发布**。全面审查通过后紧接着进行系统部署；系统部署是独立阶段，不随发布脚本自动发生，没有已确认目标时在该阶段如实记录“未部署”，随后才归档并发布。

| 动作 | 产出 | 时机与是否自动 |
|---|---|---|
| 系统部署 | 把本次通过全面审查的版本交付到已确认的服务器/运行环境：备份、增量、构建、启动或更新 | 全面审查通过后的独立阶段；**不随发布自动发生**，只针对已确认目标与授权范围，仓库/CI 不擅自连接服务器 |
| 部署验证 | 目标机的容器健康、入口、登录、持久化、已测/未测记录 | 随系统部署实际执行；结果写入测试报告与上线记录，未部署或未执行不得写成已上线 |
| 版本发布 | 推送版本分支、`vX.Y.Z` tag、GitHub Release，并合回集成分支（慕斯 `admin-penal`，派生项目 `main`） | 系统部署阶段已有结论、文档定稿并归档后自动执行，无需另行请示；不负责连接服务器 |

本地开发进程、CI 的一次性 MySQL/Redis、`compose config` 渲染都不是目标服务器部署证据。

## 2. 初始化访谈：是否有服务器及环境信息

`project-init` 在派生新项目时询问以下内容；没有服务器也可以初始化，答案如实记录，不逼用户当场购买或提供凭据。模板源自身不运行初始化，也不内置任何真实目标。

| 主题 | 要问什么 | 记录口径 |
|---|---|---|
| 是否已有可用服务器 | 有 / 暂无（仅本地开发）/ 尚未确定 | `DEPLOY_TARGET=server / none / undecided` |
| 连接定位（仅有服务器） | 可访问主机名或公网 IP、SSH 端口（默认 22）、登录用户、本机私钥文件路径引用 | `DEPLOY_HOST`、`DEPLOY_SSH_PORT`、`DEPLOY_SSH_USER`、`DEPLOY_SSH_KEY_REF`；不存私钥正文 |
| 目标机概况 | 云厂商或机房（可选）、OS/发行版、CPU 架构、核数、内存 MB、可用磁盘 GB | `DEPLOY_PROVIDER`、`DEPLOY_OS`、`DEPLOY_ARCH`、`DEPLOY_CPU_CORES`、`DEPLOY_MEMORY_MB`、`DEPLOY_DISK_FREE_GB`；未知留空，只读核查后补 |
| 容器运行时 | 是否已安装并可使用 Docker 与 Compose、能否拉取基础镜像 | `DEPLOY_RUNTIME=docker-compose / docker-no-compose / none / unknown` |
| 放置与既有中间件 | 期望部署目录、是否已有本机 MySQL/Redis、是否需要备份目录 | `DEPLOY_DIR`、`DEPLOY_EXISTING_MYSQL`、`DEPLOY_EXISTING_REDIS`、`DEPLOY_BACKUP_DIR`；本项目 Compose 自带独立 MySQL/Redis，不复用宿主机实例 |
| 访问与证书 | 域名、公开访问 URL、计划暴露的 HTTP/HTTPS 端口、TLS 由已有反向代理/宿主机代理/ACME 证书/暂不启用哪种方式负责 | `DEPLOY_DOMAIN`、`DEPLOY_PUBLIC_URL`、`DEPLOY_HTTP_PORT`、`DEPLOY_HTTPS_PORT`、`DEPLOY_TLS_MODE=existing-proxy / host-proxy / acme / none / undecided` |
| 运维责任 | 谁负责服务器与域名、可维护窗口、备注 | `DEPLOY_MAINTENANCE_WINDOW`、`DEPLOY_OWNER`、`DEPLOY_NOTES` |

**绝不采集或粘贴**：登录密码、私钥/证书正文、Token、云厂商 AK/SK、数据库口令、`.env` 内容、客户/员工个人信息。需要用户在本机或目标环境自行填写的密钥，只告诉其变量名与安全位置。不要因为用户提到服务器就立刻执行 SSH、拉镜像、开端口或改防火墙。

## 3. 本机私有目标档案

- 受跟踪示例：[`deploy/target.local.env.example`](../../deploy/target.local.env.example)，只含占位与非敏感默认值。
- 实际档案：`deploy/target.local.env`。**初始化收尾器按访谈答案生成；模板源自带示例，不带真实档案。** 可在本机手工创建：

  ```bash
  cp deploy/target.local.env.example deploy/target.local.env
  # 仅在本机编辑；不要把真实主机信息或任何凭据提交、粘贴到对话/工单
  ```

- `deploy/.gitignore` 忽略 `target.local.env`，`.dockerignore` 同时排除它；用 `git check-ignore -v deploy/target.local.env` 可确认它不会被跟踪。派生项目应检查初始化后的 `git status --ignored`，不得强制添加。
- 它是**环境定位清单**，不是应用配置，不被后端读取、不替代 `deploy/.env`。`.env` 只保存数据库/Redis/JWT 等密钥，两者分开。
- 状态为 `none`：只做本地开发/部署待办，不执行远程步骤。`undecided`：先补答案再部署。`server` 但字段为空/unknown：先向用户补齐或仅做只读核查，不猜测生产事实。
- 初始化收尾器可写入的基础参数见 `.agents/skills/project-init/SKILL.md`；其余 OS/容量/备份等信息在目标机只读核查后由维护者更新本机档案。

## 4. 部署前只读核查与范围确认

目标为 `server` 且用户要求部署时，先做只读核查，不修改目标机：

```bash
# 以目标档案中的实际值替换占位；不要把私钥正文或口令放到命令行
ssh -p <SSH端口> -i <本机私钥路径> <SSH用户>@<主机> \
  'id; uname -a; cat /etc/os-release | head -4; docker version; docker compose version; df -h; free -m; ss -ltn'
```

向用户汇报并确认：目标主机与目录、Compose 将占用/暴露的端口、域名/TLS 现状、是否已有同名容器或数据卷、首次部署还是升级、备份与回退办法、维护窗口。任一关键项不明或可能覆盖既有数据时先停。TLS、DNS、防火墙、云安全组、备份调度由环境负责人落实；仓库只提供 HTTP 应用入口与文档，不能宣称自动完成 HTTPS 公网加固。

## 5. Compose 交付物与配置

| 路径 | 作用 |
|---|---|
| `deploy/docker-compose.yml` | 模板项目名 `mousse`；四服务 `mousse-mysql/redis/backend/frontend`、健康检查、命名卷与内部网络 |
| `deploy/.env.example` | 应用密钥变量名与占位值；真实 `.env` 不入库 |
| `deploy/target.local.env.example` | 本机部署目标档案示例；不含密钥，不参与镜像构建 |
| `deploy/config/application.yml` | 容器内只读外置配置，数据源/Redis/JWT/上传日志路径从环境变量取 |
| `deploy/backend/Dockerfile` | Maven + Temurin 17 多阶段构建 jar，运行时非 root 用户，curl 健康检查 |
| `deploy/frontend/Dockerfile`、`nginx.conf` | Node 22 构建静态资源，Nginx 1.26 托管 SPA、gzip/安全头/缓存、`/prod-api/` 反代 |
| `deploy/mysql/conf.d/client-charset.cnf` | MySQL 客户端/服务 utf8mb4 配置 |

前端 Nginx 只发布 80 到宿主 `${HTTP_BIND}:${HTTP_PORT}`（默认 `0.0.0.0:8088`）。MySQL、Redis、后端端口不发布到宿主，避免绕过 Nginx 直连后端或暴露数据库。镜像标签随项目版本维护，部署以实际提交/标签构建产物为准。

## 6. 配置与启动

```bash
cd deploy
cp .env.example .env
# 仅在本机/目标环境编辑 .env：
#   MYSQL_ROOT_PASSWORD / MYSQL_PASSWORD / REDIS_PASSWORD / JWT_SECRET 替换为强随机值
#   MYSQL_DATABASE / MYSQL_USER 可按项目调整；模板默认 mousse 与 mousse
#   HTTP_BIND / HTTP_PORT 按实际暴露面设置；对外网暴露前配置 TLS 反代与访问控制
docker compose up -d --build
docker compose ps
```

- `.env.example` 的 `__REPLACE__` 是占位不是口令；强随机值示例：`openssl rand -base64 36 | tr -dc 'A-Za-z0-9@%^_+=' | head -c 32; echo`。不同变量不要复用同一值。
- 先确认 Docker daemon/Compose 真实可用；没有运行时只做静态校验，不汇报已部署：

  ```bash
  docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
  ```

  `config` 通过只证明 YAML 插值与渲染有效，不等于镜像构建、容器健康、升级持久化或业务验收。

## 7. 首次初始化与启动顺序

1. 模板的 `mousse-mysql` 用命名卷保存数据，首次建卷按挂载顺序执行 `backend/sql/ry_20260417.sql` → `quartz.sql` → `mousse_v0.1.0.sql`（模板源历史文件名；派生项目初始化时改为项目当前版本文件名）。healthcheck 确认数据库可用。派生项目清理示例后首次只导入两份基线，业务增量由项目按版本维护并挂载。
2. `mousse-redis` 启用 AOF 与 `requirepass`，使用 `.env` 的 `REDIS_PASSWORD`，healthcheck 走认证 ping。
3. `mousse-backend` 等待 MySQL/Redis healthy，以非 root 用户运行；配置只读挂到 `/app/config/application.yml`，日志/上传在命名卷 `/home/mousse/logs`、`/home/mousse/uploadPath`。`DB_URL` 指向 `mousse-mysql:3306/<MYSQL_DATABASE>`，`REDIS_HOST=mousse-redis`，`JWT_SECRET` 由 Compose 注入；启动后 curl `/captchaImage` 200 为健康。
4. `mousse-frontend` 等待 backend healthy，Nginx 服务 SPA，未知路由回落 `/index.html`；`/prod-api/` 代理到 `mousse-backend:8080/` 去前缀，保留 Host/真实 IP/协议头，超时 60s，上传 40m。

派生项目的 slug/服务名随初始化改名以实际 Compose 为准。已有 MySQL 卷不会自动重跑初始化 SQL。修改 SQL 后要重建本地卷必须先确认数据可丢弃并取得授权；生产迁移不在模板范围，需独立版本增量与备份方案，禁止直接对已有数据卷执行清空。

## 8. 验证与排障

```bash
docker compose ps
docker compose logs --tail=100 mousse-mysql mousse-backend mousse-frontend
curl -i http://localhost:${HTTP_PORT:-8088}/
curl -i http://localhost:${HTTP_PORT:-8088}/prod-api/captchaImage
```

- 真正部署的验收记录应来自目标机实际命令：四服务状态/健康、首次初始化、前端首页经 Nginx、验证码代理、登录主流程、头像与附件限制。若目标机不可用，写“未部署/未执行”，不把本机进程或 config 渲染写为服务器验收。
- 后端不健康：看日志中数据库连接、Redis 口令、`JWT_SECRET` 是否与容器环境一致；不要用占位值直接 `up`，先在私有 `.env` 替换。
- 页面 502：确认 backend healthy、Nginx `proxy_pass` 服务名与 Compose 服务名一致；改服务名/项目 slug 时同步 `nginx.conf`、外置配置与健康依赖。
- 登录后附件头像 404/403：检查 `/prod-api/profile/avatar/` 只读反代；其它非头像 `/prod-api/profile/` 应 403，附件上传/受保护下载仍走鉴权接口；后端端口不得对外暴露。
- 数据库初始化失败：首次建卷日志显示失败脚本；修正后仅在可丢弃环境用全新卷重验，保留原卷数据优先于清卷。
- 示例工单编号使用 Redis 当日计数器：若单独回滚数据库或清空 Redis（AOF/卷）而库中已有旧票，当日新票可能连续撞号返回 409。备份、恢复演练必须将数据库与 Redis 一并考虑；模板不提供自动修复或备份脚本。

## 9. 更新、备份与安全边界

- 已有命名卷不会因换镜像/重启自动重跑 SQL；版本表结构变化须另写幂等增量、备份并演练恢复。`docker compose down -v` 会清空卷，只可用于明确可丢弃且获授权的一次性环境。仓库不提供自动备份、零停机升级或回滚账本；上线前由环境负责人落实实际备份、演练与回退方案。
- `.env`、私钥、带真实口令的环境文件、备份、日志、上传内容不入库；`deploy/target.local.env` 也不入库、不进镜像。`deploy/.env.example` 只保留空值或占位。
- 不要将内置管理员 `B0001` 或示例人员 `B0002`–`B0004` 的公开初始口令原样暴露到公网；部署前必须改密、替换散列或由管理员初始化后禁用默认口令。示例角色与人员只在本地体验/演示，按需清理。
- 后端非 root 运行；固定基础镜像版本并锁定依赖。生产公网入口的 TLS 终止、WAF/限流、安全组/主机防火墙、日志与监控、密钥轮换由实际环境负责；仅 Compose HTTP 配置不是完整公网加固方案。
- 本仓库的 CI 不执行真实部署、不连接服务器；系统部署只在全面审查通过后、版本归档前，针对用户确认的目标按本手册执行并留证；版本发布脚本不包含部署步骤。
