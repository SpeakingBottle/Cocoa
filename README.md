<p align="center"><img src="frontend/src/assets/logo/logo.svg" width="104" height="104" alt="慕斯 Mousse 系统图标"></p>

<h1 align="center">慕斯 · Mousse</h1>

<!-- init:replace id="readme-tagline" -->
<p align="center">Cocoa 的后台管理领域模板：通用后台开箱可用，特色业务按自己的规则生长。</p>
<!-- /init:replace -->

## 项目简介

<!-- init:replace id="readme-intro" -->
慕斯是 Cocoa 面向后台管理场景的领域项目模板，也是可直接运行的通用后台与派生新项目的起点。当前版本 `0.2.0`。

- **通用后台**：内置用户、角色、菜单、部门、岗位、字典、参数、通知公告、操作与登录日志、在线用户、定时任务与服务监控等原生系统管理能力。
- **界面与外观**：登录、注册、锁屏、首页与个人中心体验一致；五套皮肤均支持亮色、暗色与跟随系统，提供加载、空态、更新日志与响应式窄窗口。
- **工程体系**：`AGENTS.md` 统一协作规则与文档导航，人工复核为交付硬门禁，配套设计技能、文档钩子、静态契约与 CI；示例模块只用于演示基座能力，初始化时清理。
<!-- /init:replace -->

- **后端**：Spring Boot 4.0.8 / Java 17 / MyBatis / Spring Security / Redis / MySQL 8 / Quartz
- **前端**：Vue 3.5 / TypeScript / Vite 6 / Element Plus 2.13 / Pinia
- **交付**：Node 22 构建、Maven 多模块、Docker Compose 四服务（源码构建）

仓库只保留通用占位配置，不含真实凭据、内部地址或客户数据。

## 部署目标

<!-- init:replace id="readme-deploy-note" -->
模板源尚未确认部署目标，本机没有已确认的部署目标档案；未执行真实部署，确认服务器情况后再按部署手册推进。
<!-- /init:replace -->

部署目标档案只在本机，不入库、不进镜像，也不存放任何口令或私钥正文。真实部署步骤、TLS、备份与安全边界统一见[部署手册](doc/system-develop/deployment.md)。

## 快速开始

前置环境：JDK 17+、Maven 3.9+、Node 22 与 npm、MySQL 8.0+、Redis 6+。首次使用请先阅读 [AGENTS.md](AGENTS.md)；涉及真实需求前，先按 `.agents/skills/system-design/SKILL.md` 产出慕斯自己的设计四件套。

### 1. 准备数据库

在同一 MySQL 库中按顺序执行两份基线脚本。脚本不创建业务工号，请登录后自行创建工号并分配角色：

```bash
mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS mousse DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/ry_20260417.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/quartz.sql
```

- `ry_20260417.sql` 是清洗后的原生基线，仅包含通用系统表与内置管理员数据，不包含系统工具、代码生成表、冗余参数或上游内置资料；`quartz.sql` 创建定时任务表。业务模块的表、字典、角色、菜单与授权由项目自行编写幂等增量脚本。
- 内置管理员工号为 `B0001`（昵称「慕斯」），初始口令沿用上游公开占位值 `admin123`；新增用户时工号可留空，由系统从 `B0002` 起自动分配。**首次登录立即改密**；非本地环境上线前必须在数据库中替换公开口令散列，或由管理员完成初始化后禁用默认口令。
- 重建开发库会清空数据，仅对确认可丢弃的本机库执行，详见[本地重建手册](doc/system-develop/local-rebuild.md)。

### 2. 启动后端

连接信息只通过本机环境变量提供，不写入仓库：

```bash
export DB_URL='jdbc:mysql://localhost:3306/mousse?useUnicode=true&characterEncoding=utf8&zeroDateTimeBehavior=convertToNull&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai'
export DB_USERNAME=root DB_PASSWORD='你的本地数据库口令'
export JWT_SECRET="$(openssl rand -base64 72 | tr -d '\n')"
cd backend
mvn -B -ntp -DskipTests package
java -jar ruoyi-admin/target/ruoyi-admin.jar
```

Redis 默认连接 `localhost:6379` 的 `0` 号库、无口令；需要时设置 `REDIS_HOST`、`REDIS_PORT`、`REDIS_DATABASE`、`REDIS_PASSWORD`。其他可选变量包括 `SERVER_PORT`（默认 `8080`）、`MOUSSE_UPLOAD_PATH` 与 `LOG_PATH`。`GET http://localhost:8080/captchaImage` 返回 HTTP 200 可作为启动探针；Windows PowerShell 使用同名的 `$env:变量='值'` 语法。

### 3. 启动前端

```bash
cd frontend
npm ci
npm run dev
```

开发服务器默认运行在 `http://localhost:80`，Vite 将 `/dev-api` 代理到 `vite.config.ts` 的 `baseUrl`（默认 `http://localhost:8080`）；后端改端口时同步修改并重启。页面标题由 `frontend/.env.*` 的 `VITE_APP_TITLE` 注入，当前为 `慕斯`。

### 4. Docker Compose（可选）

`deploy/` 提供从源码构建的四服务编排：`mousse-mysql`、`mousse-redis`、`mousse-backend`、`mousse-frontend`。

```bash
cd deploy
cp .env.example .env    # 仅在本机为 MYSQL_* / REDIS_PASSWORD / JWT_SECRET 填入强随机值，.env 不入库
docker compose up -d --build
docker compose ps
```

默认从 `http://localhost:8088` 访问（`HTTP_PORT` 可调）。MySQL、Redis 与后端端口不对外发布；Nginx 仅放行 `/prod-api/profile/avatar/` 只读头像直链，其他 `/prod-api/profile/` 访问返回 403。首次创建数据卷才会导入基线 SQL；已有卷不会自动重跑脚本，`docker compose down -v` 会清空本机卷，仅在确认可丢弃并获授权后使用。详细配置与排障见[部署手册](doc/system-develop/deployment.md)。仅校验编排可解析：

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
```

<!-- init:drop -->
## 从模板派生新项目

慕斯模板自身不在源仓库运行初始化。请在独立副本或派生仓库中操作：

1. 阅读并触发 [`.agents/skills/project-init/SKILL.md`](.agents/skills/project-init/SKILL.md) 完成访谈，确定项目名称、定位、版权、初始化待办，以及是否已有服务器、系统环境、域名/TLS 等非敏感部署信息。口令、私钥正文与 Token 不进入对话或仓库。
2. 预检后执行品牌阶段（仅 `--apply` 写入）：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . \
     --zh-name "新项目" --en-name NewProject --slug newproject --author "版权人" --year 2026
   ```

3. 补充一句话定位与品牌语，预检后执行收尾阶段：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向某类团队的核心业务后台" --tagline "一句面向用户的品牌语" \
     --release-date 2026-12-26 --deploy-target undecided
   ```

   若确认已有服务器，可将 `--deploy-target` 设为 `server` 并传入部署参数；收尾器会生成仅本机可见、已被 git 与 Docker 忽略的 `deploy/target.local.env`。参数与字段见 project-init 技能和部署手册。

4. 审阅生成物，按生成 README 的「初始化待办」替换原创品牌资产、完成真实需求设计并验收。派生项目保留通用后台与首页，清理示例模块、操作指南、模板历史与一次性脚本；后续以自己的 `main` 为集成分支。

模板维护者可通过 `python .agents/hooks/check_template.py . --with-build` 验证两阶段初始化及生成项目的真实 Maven/npm 构建，详见[测试策略](doc/system-develop/testing-strategy.md)。
<!-- /init:drop -->

## 目录结构

```text
.
├── backend/                  Maven 聚合根：原生管理能力、业务模块与 SQL
│   └── sql/                  清洗后的原生基线、定时任务表与版本增量
├── frontend/                 Vue 3 管理端；.env.* 注入页面标题
├── deploy/                   docker-compose.yml、Dockerfile、Nginx、外置配置示例
├── doc/
│   ├── system-design/        系统设计真源：数据字典、页面、业务流程、权限矩阵
│   ├── system-develop/       开发机制、测试、回归、重建、部署与上线
│   ├── history-version/      已归档版本的实现指南与测试报告
│   └── vX.Y.Z-implementation-guide.md / vX.Y.Z-test-report.md
├── e2e/                      run.py 统一入口：static 静态契约 / local 真实服务场景
├── .agents/                  随仓库受版本控制的技能与钩子
├── .github/                  CI、Issue 与 PR 模板
├── AGENTS.md / CHANGELOG.md / LICENSE
```

## 开发工作流

<!-- init:replace id="readme-workflow" -->
慕斯与派生项目共用同一套版本节奏。下面是要点，完整交互协议、提交约定与工作流规则见 [AGENTS.md](AGENTS.md)。

1. **需求与设计**：使用 `system-design` 技能，把范围、数据字典、页面设计、业务流程与权限矩阵落实到 `doc/system-design/`，再形成 Task 化的实现指南。
2. **版本准备**：先确认上一版本已发布并归档，再从集成分支拉出 `feature/vX.Y.Z`（功能）或 `fix/vX.Y.Z`（修复）。慕斯模板的集成分支是 `admin-penal`，不使用单独的 `vX.Y.Z` 作为开发分支；派生项目以自己的 `main` 为集成分支。同步各处版本号，并在 `CHANGELOG.md` 记录待发布变更。
3. **开发实现**：按实现指南逐 Task 编码，每个 Task 完成即本地提交，提交信息形如 `vX.Y.Z: TaskN 摘要`。只跑受影响测试与静态检查；修 bug 必须先补能复现问题的回归断言。
4. **人工复核**：在可运行实例上由真实使用者复核主流程、关键负向场景与界面观感。自动化测试、类型检查、构建和代码评审都不能替代这一步；反馈作为本版变更处理，修复后重跑受影响检查并请用户复验。
5. **全面审查**：人工复核确认后冻结本次候选代码并自查全部变更；在最终代码上运行全量后端测试与打包、前端 lint/typecheck/生产构建、静态契约、Compose 配置，以及适用的真实数据库、E2E、浏览器验收与回归清单，核对设计文档、开发文档、用户更新说明与实际实现同口径。审查发现问题先修复并复跑；涉及用户可见行为的变化必须回到人工复核。
6. **系统部署**：全面审查通过后紧接系统部署。按[部署手册](doc/system-develop/deployment.md)对本机目标档案只读核查，在已确认范围及授权内备份、构建或更新，并验证健康检查、登录与数据持久化。没有服务器信息、目标未确定或用户未要求部署时，在本阶段明确记录“未部署”及原因后结束。系统部署是独立阶段，不随版本发布脚本自动发生。
7. **版本归档**：系统部署阶段结束后冻结版本，集中同步系统设计、开发文档、用户更新说明与 `CHANGELOG.md`，补齐最终计数、产物、人工复核结论及实际部署或未部署记录；将进行中的实现指南与测试报告移入 `doc/history-version/`，清理原型与临时报告。
8. **版本发布**：人工复核已确认、全面审查通过、系统部署阶段已有结论且版本归档提交完成后，自动推送当前版本分支，创建并推送 annotated tag，按 `CHANGELOG.md` 创建 GitHub Release，合回项目自己的目标集成分支并核对远端与 CI。慕斯模板自身合回 `admin-penal`，不合并旧 `main`；派生项目自动发布并合回自己的 `main`。远端功能分支不自动删除，仓库可见性与保护规则仍需单独授权。
<!-- /init:replace -->

## 质量门禁

```bash
# 文档钩子与静态契约（SFC 点检需要先在前端安装依赖）
python .agents/hooks/check_version_annotations.py .
python .agents/hooks/check_doc_tables.py .
python e2e/run.py static -v

# 后端单测与打包
cd backend && mvn -B -ntp test && mvn -B -ntp -DskipTests package

# 前端检查
cd frontend && npm run lint && npm run typecheck && npm run build:prod
```

- 新增业务放在独立模块 `backend/ruoyi-<模块>` 与 `frontend/src/views/<模块>`，不要塞回 `ruoyi-system` 或 `ruoyi-admin`；权限、数据范围、状态机与测试按本指南与系统设计落实。
- ESLint 与类型检查是只降不升的棘轮：新写或重写文件必须 0 error，历史基线只降不升。单测、静态契约、真库 HTTP、浏览器与容器证据分别记录，未执行项如实说明。
- 真实服务场景 `e2e/run.py local` 只对专用测试实例运行，工号与口令仅从环境变量读取，准备步骤见 `e2e/README.md`。

<!-- init:replace id="readme-init-todo" -->
<!-- /init:replace -->

## 文档与许可

- 文档职责与按任务选读统一见 [AGENTS.md](AGENTS.md)；需求与设计真源在 `doc/system-design/`，工程机制、测试规则、部署与上线在 `doc/system-develop/`；已归档版本的实现指南与测试报告在 `doc/history-version/`，进行中版本记录在 `doc/vX.Y.Z-implementation-guide.md` 与 `doc/vX.Y.Z-test-report.md`。
- 工程变更记录在中文 [CHANGELOG.md](CHANGELOG.md)，面向使用者的版本说明在 [releaseNotes.ts](frontend/src/config/releaseNotes.ts)。
- 代码以 [MIT License](LICENSE) 发布，Copyright (c) 2026 SpeakingBottle。后端沿用 RuoYi / RuoYi-Vue（MIT）；Vue、Vite、Element Plus 等第三方依赖保留各自许可与版权。
