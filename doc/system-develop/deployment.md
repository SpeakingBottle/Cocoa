# 慕斯 部署手册

> 本文件是慕斯部署的唯一权威入口：初始化时问什么、答案保存在哪里、Compose 如何配置启动、如何验证与排障、哪些安全/备份边界不能省略。仓库提供最小通用四服务编排，不含离线包、自动升级、回滚账本、备份调度或组织初始化脚本，也不代表已经上线。

## 1. 部署在版本节奏中的位置

版本阶段顺序、人工复核门禁、发布授权与版本分支清理只在 [AGENTS.md](../../AGENTS.md) ④ 维护，本手册不复制。本手册只回答系统部署阶段怎么做、如何验证与哪些边界不能省略。系统部署在全面审查通过后、版本归档与发布前独立执行，不随发布自动发生；没有已确认目标时在本阶段如实记录“未部署”，之后是否发布以 AGENTS.md 为准。版本发布是仓库收尾，不是部署，其脚本不执行本手册的服务器操作。

| 部署动作 | 产出 | 时机与边界 |
|---|---|---|
| 系统部署 | 把本次通过全面审查的版本交付到已确认服务器/运行环境：备份、增量、构建、启动或更新 | 全面审查通过后的独立阶段；**不随发布自动发生**，只针对已确认目标与授权范围，仓库/CI 不擅自连接服务器 |
| 部署验证 | 目标机容器健康、入口、登录、持久化、已测/未测记录 | 随系统部署实际执行；结果写入测试报告与上线记录，未部署或未执行不得写成已上线 |

本地开发进程、CI 的一次性服务、`compose config` 渲染都不是目标服务器部署证据。

## 2. 部署目标记录

<!-- init:replace id="deploy-target-note" -->
模板源尚未确认部署目标，本机没有已确认的部署目标档案；未执行真实部署，确认服务器情况后再按部署手册推进。
<!-- /init:replace -->

访谈只采集非敏感环境信息，绝不把登录密码、私钥/证书正文、Token、数据库口令、`.env` 内容或客户数据写入对话、仓库或目标档案。

## 3. 本机私有目标档案

- 受跟踪示例：`deploy/target.local.env.example`，只有占位与非敏感默认值。
- 实际档案：`deploy/target.local.env`，由初始化流程按访谈生成，也可在本机 `cp deploy/target.local.env.example deploy/target.local.env` 后补充。`deploy/.gitignore` 与 `.dockerignore` 已排除它；用 `git check-ignore -v deploy/target.local.env` 确认未跟踪，禁止强制添加。
- 字段：`DEPLOY_TARGET`（server / none / undecided）、`DEPLOY_HOST`、`DEPLOY_SSH_PORT`、`DEPLOY_SSH_USER`、`DEPLOY_SSH_KEY_REF`（只写本机路径引用）、`DEPLOY_PROVIDER`、`DEPLOY_OS`、`DEPLOY_ARCH`、`DEPLOY_CPU_CORES`、`DEPLOY_MEMORY_MB`、`DEPLOY_DISK_FREE_GB`、`DEPLOY_RUNTIME`、`DEPLOY_DIR`、`DEPLOY_EXISTING_MYSQL`、`DEPLOY_EXISTING_REDIS`、`DEPLOY_DOMAIN`、`DEPLOY_PUBLIC_URL`、`DEPLOY_HTTP_PORT`、`DEPLOY_HTTPS_PORT`、`DEPLOY_TLS_MODE`、`DEPLOY_MAINTENANCE_WINDOW`、`DEPLOY_BACKUP_DIR`、`DEPLOY_OWNER`、`DEPLOY_NOTES`。未知项先留空/unknown，只读核查后更新。
- 它是环境定位清单，不是应用配置，不被后端读取，不替代保存密钥的部署环境 `deploy/.env`。`none` 时只做本地开发；`undecided` 先补答案；`server` 但信息不全时先补齐或只读核查，不猜测生产事实。

## 4. 只读核查与范围确认

目标为 `server` 且用户要求部署时，先只读检查，不修改目标机：

```bash
# 用目标档案实际值替换占位；不要把私钥正文或口令放到命令行
ssh -p <SSH端口> -i <本机私钥路径> <SSH用户>@<主机> \
  'id; uname -a; cat /etc/os-release | head -4; docker version; docker compose version; df -h; free -m; ss -ltn'
```

向用户汇报并确认：目标主机与目录、将占用的端口、域名/TLS 现状、已有同名容器或数据卷、首次部署或升级、备份与回退办法、维护窗口。关键项不明或可能覆盖既有数据时先停。TLS、DNS、防火墙、安全组、备份调度与监控由环境负责人落实；仓库只提供 HTTP 入口配置，不自动完成公网 HTTPS 加固。

## 5. 本项目 Compose 资产

- `deploy/docker-compose.yml`：项目名 `mousse`，服务 `mousse-mysql`、`mousse-redis`、`mousse-backend`、`mousse-frontend`，含健康检查、命名卷与内部网络。镜像标签随项目版本维护。
- `deploy/.env.example`：应用密钥变量与占位，真实 `.env` 只在本机/目标环境；`deploy/target.local.env*` 不参与应用启动与镜像构建。
- `deploy/config/application.yml`：容器只读外置配置，敏感值全部来自环境变量。
- `deploy/backend/Dockerfile`、`deploy/frontend/Dockerfile`、`deploy/frontend/nginx.conf`、`deploy/mysql/conf.d/client-charset.cnf`：源码构建、非 root 后端、Nginx 静态托管与代理、字符集。

只有前端 Nginx 发布 `${HTTP_BIND}:${HTTP_PORT}` 到宿主（默认 `0.0.0.0:8088`）；MySQL、Redis、后端端口不对外发布。新增业务模块时同步后端 Dockerfile 的 POM/jar 复制、部署卷/端口/超时与本机目标档案，业务模块按独立模块接入，不依赖示例模块。

## 6. 配置与启动

```bash
cd deploy
cp .env.example .env
# 仅在本机/目标环境编辑 .env：为 MYSQL_ROOT_PASSWORD、MYSQL_PASSWORD、REDIS_PASSWORD、JWT_SECRET 填强随机值
# 需要时调整 MYSQL_DATABASE/MYSQL_USER、HTTP_BIND/HTTP_PORT；对外网先落实 TLS 反代和访问控制
docker compose up -d --build
docker compose ps
```

不同变量不要复用同一口令；强随机值可由 `openssl rand -base64 36 | tr -dc 'A-Za-z0-9@%^_+=' | head -c 32; echo` 生成。无 Docker 时仅做静态校验：

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
```

`config` 通过只证明编排可渲染，不等于镜像构建、容器健康、持久化或上线验收。

## 7. 初始化顺序与验证排障

1. `mousse-mysql` 首次建卷按 Compose 挂载顺序导入清洗后的原生基线 `backend/sql/ry_20260417.sql` 与 `backend/sql/quartz.sql`<!-- init:replace id="deploy-demo-sql-note" -->，以及模板源示例模块增量 `backend/sql/mousse_v0.1.0.sql`（示例工单表、四组字典、三个示例角色、内置示例人员 B0002–B0004，并把默认工号序列推进到 B0005）<!-- /init:replace -->；healthcheck 可用后 `mousse-redis` 以 AOF 与 `requirepass` 启动；`mousse-backend` 等两者 healthy 后启动，`mousse-frontend` 再等待后端 healthy。已有卷不会自动重跑 SQL；业务表由项目自己的幂等增量挂载并验证首次/重跑。
2. 后端非 root，运行配置只读、日志/上传落命名卷；`DB_URL`、`REDIS_HOST`、`JWT_SECRET` 等由 Compose 环境注入。前端 `/prod-api/` 去前缀反代后端，Nginx 仅允许只读头像 `/prod-api/profile/avatar/`，其它 `/prod-api/profile/` 直链返回 403；受保护附件仍走鉴权接口，后端端口不得对外暴露。
3. 在目标机记录实际结果：

```bash
docker compose ps
docker compose logs --tail=100 mousse-mysql mousse-backend mousse-frontend
curl -i http://localhost:${HTTP_PORT:-8088}/
curl -i http://localhost:${HTTP_PORT:-8088}/prod-api/captchaImage
```

4. 页面 502 先看 backend 是否 healthy、Nginx 上游是否与服务名同步；后端不健康查数据库/Redis 连接与 JWT 注入；附件 404/403 查只读头像反代及非头像直链 403；初始化失败查首次建卷日志，仅对可丢弃环境用全新卷重验，不直接清真实数据卷。
5. 真正部署时还要在目标实例验证验证码登录、主流程与重启数据持久化；若没有实际执行，写“未部署/未执行”，不把本机进程或 `config` 当服务器证据。

## 8. 更新、备份与安全边界

- 已有命名卷不会因换镜像或重启自动重跑 SQL；表结构变化须写幂等增量、备份并演练恢复。`docker compose down -v` 会清空卷，只可用于明确可丢弃且获授权的一次性环境。备份、日志、上传与回滚方案由环境负责人落实，仓库不提供自动备份、零停机升级或回滚账本。
- `.env`、私钥、真实凭据、`deploy/target.local.env`、备份、日志与上传内容不入库；示例文件只保留占位。后端以非 root 运行，依赖与基础镜像固定版本。
- 公开部署前必须替换管理员 `B0001` 的公开初始口令散列或改密；不要将演示账号与弱口令暴露到公网。TLS 终止、WAF/限流、防火墙/安全组、日志监控、密钥轮换和最小权限由实际环境落实。
- 本项目 CI 不执行真实部署、不连接服务器；系统部署只在全面审查通过后、版本归档前，针对用户确认的目标按本手册执行并留证；版本发布不包含部署步骤，其规则统一见 AGENTS.md。
