<p align="center"><img src="frontend/src/assets/logo/logo.svg" width="104" height="104" alt="慕斯 Mousse 系统图标"></p>

<h1 align="center">慕斯 · Mousse</h1>

<p align="center">Cocoa 的后台管理领域模板：通用后台开箱可用，特色业务按自己的规则生长。</p>

## 项目简介

慕斯是 Cocoa 面向后台管理场景的领域项目模板。它既是可直接运行的通用后台，也是派生新项目的起点：保留若依成熟的系统管理能力，补齐统一的界面规范、工程治理与接入示例，让团队把主要精力放在自己的特色业务上。

- **通用后台开箱可用**：内置用户、角色、菜单、部门、岗位、字典、参数、通知公告、日志、在线用户、定时任务与服务监控；已下线表单构建、代码生成等模板工具及对应菜单、表和无用参数。
- **界面规范统一继承**：经典、琥珀、青岚、绯霞、靛蓝五套皮肤均支持亮色、暗色与跟随系统，统一登录、首页、列表页、加载、空态与窄窗口体验；默认头像是晚霞山居照片，个人上传的头像优先。
- **业务接入有例可循**：独立示例工单用最小完整流程示范数据范围、状态流转、权限、防重复提交与并发冲突，是接入参考，不要求派生项目照搬其复杂度。
- **工程体系随项目带走**：需求设计、Task 开发、人工复核、全面审查、系统部署、版本归档、自动发布、测试棘轮与部署手册均可继承；`project-init` 会生成派生项目专属文档，并清理慕斯品牌、示例与模板入口。

| 项目信息 | 当前口径 |
|---|---|
| 产品版本 | `0.2.0`，发布状态与验证证据见 [CHANGELOG.md](CHANGELOG.md)，历史版本见 `doc/history-version/` |
| 技术栈 | Spring Boot 4.0.8 / Java 17 / MyBatis / Redis / MySQL 8；Vue 3.5 / TypeScript / Vite 6 / Element Plus 2.13 / Pinia |
| 许可与维护 | MIT License，Copyright (c) 2026 SpeakingBottle |

仓库只保留通用占位配置，不含真实凭据、内部地址或客户数据。

## 快速开始

前置环境：JDK 17+、Maven 3.9+、Node.js 22 与 npm 10+、MySQL 8.0+、Redis 6+。数据库字符集使用 `utf8mb4`。完整启停与排障见[本地重建手册](doc/system-develop/local-rebuild.md)。

### 1. 准备数据库

创建空库，然后在同一库中按顺序导入原生基线、定时任务表与慕斯示例增量：

```bash
mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS mousse DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/ry_20260417.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/quartz.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/mousse_v0.1.0.sql
```

- `ry_20260417.sql` 是清洗后的若依基线，只保留管理员与根部门；`quartz.sql` 创建定时任务表。
- `mousse_v0.1.0.sql` 是幂等的示例增量，创建示例工单，预置三角色与三名示例人员：`B0002` 张三（申请人）、`B0003` 李四（处理人）、`B0004` 王五（主管）。文件名是已发布脚本标识，不随产品版本改名。
- 内置管理员工号为 `B0001`，初始口令沿用上游公开占位值 `admin123`，只适合本地首次体验。首次登录请立即改密；任何非本地环境上线前都必须替换口令并完成[上线检查](doc/system-develop/go-live-checklist.md)。

### 2. 启动后端

通过环境变量提供连接信息，不要把真实口令写入仓库：

```bash
export DB_URL='jdbc:mysql://localhost:3306/mousse?useUnicode=true&characterEncoding=utf8&zeroDateTimeBehavior=convertToNull&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai'
export DB_USERNAME=root DB_PASSWORD='你的本地数据库口令'
export JWT_SECRET="$(openssl rand -base64 72 | tr -d '\n')"
cd backend
mvn -B -ntp -DskipTests package
java -jar ruoyi-admin/target/ruoyi-admin.jar
```

Redis 默认连接 `localhost:6379` 的 `0` 号库、无口令；需要时设置 `REDIS_HOST`、`REDIS_PORT`、`REDIS_DATABASE`、`REDIS_PASSWORD`。`GET http://localhost:8080/captchaImage` 返回 HTTP 200 即表示后端已启动。Windows PowerShell 请使用同名的 `$env:变量='值'` 语法。

### 3. 启动前端

```bash
cd frontend
npm ci
npm run dev
```

开发服务器默认运行在 `http://localhost:80`，并把 `/dev-api` 代理到 `vite.config.ts` 中配置的后端地址（默认 `http://localhost:8080`）。后端端口不同时需修改并重启前端。质量脚本为 `npm run lint`、`npm run typecheck`、`npm run build:prod`。

启动后可用 `B0001` / `admin123` 登录，在右上角「主题皮肤」查看五套皮肤与明暗模式，并沿侧栏体验系统管理、更新日志与示例工单。

### 4. Docker Compose（可选）

```bash
cd deploy
cp .env.example .env    # 在本机填写强随机口令与 JWT_SECRET，.env 不入库
docker compose up -d --build
docker compose ps
```

只有前端入口对外，默认访问 `http://localhost:8088`，数据库、Redis 与后端端口不发布。仅校验编排渲染可运行：

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
```

配置项、首次建卷、升级备份、初始化服务器信息与排障统一见[部署手册](doc/system-develop/deployment.md)。`config` 通过只说明编排可解析，不代表容器或真实部署已验收。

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

## 目录结构

```text
.
├── backend/                  Maven 多模块根：原生管理能力、独立示例模块与 SQL
│   └── sql/                  清洗后的原生基线、定时任务表与示例增量
├── frontend/                 Vue 3 管理端；src/views/demo/ticket 为示例工单页面
├── deploy/                   Compose、Dockerfile、Nginx 与外置配置示例
├── doc/
│   ├── system-design/        系统设计真源：数据字典、页面、业务流程、权限矩阵
│   ├── system-develop/       工程机制、测试、部署、回归、上线与本地重建
│   └── history-version/      已验收归档版本的实现指南与测试报告
├── e2e/                      run.py 统一入口：静态契约与真实服务 HTTP 回归
├── .agents/                  随仓库维护的技能与质量钩子
├── .github/                  CI、Issue 与 PR 模板
├── AGENTS.md                 协作规则、开发工作流与唯一文档导航
├── CHANGELOG.md              中文工程变更日志
└── README.md / LICENSE       项目说明与许可证
```

## 开发工作流

慕斯与派生项目共用同一套版本节奏。下面是要点，完整交互协议、提交约定与工作流规则见 [AGENTS.md](AGENTS.md)。

1. **需求与设计**：使用 `system-design` 技能，把范围、数据字典、页面设计、业务流程与权限矩阵落实到 `doc/system-design/`，再形成 Task 化的实现指南。
2. **版本准备**：先确认上一版本已发布并归档，再从集成分支拉出 `feature/vX.Y.Z`（功能）或 `fix/vX.Y.Z`（修复）。慕斯模板的集成分支是 `admin-penal`，不使用单独的 `vX.Y.Z` 作为开发分支；派生项目以自己的 `main` 为集成分支。同步各处版本号，并在 `CHANGELOG.md` 记录待发布变更。
3. **开发实现**：按实现指南逐 Task 编码，每个 Task 完成即本地提交，提交信息形如 `vX.Y.Z: TaskN 摘要`。只跑受影响测试与静态检查；修 bug 必须先补能复现问题的回归断言。开发期不提前推送功能分支。
4. **人工复核**：在可运行实例上由真实使用者复核主流程、关键负向场景与界面观感。自动化测试、类型检查、构建和代码评审都不能替代这一步；反馈作为本版变更处理，修复后重跑受影响检查并请用户复验。
5. **全面审查**：人工复核确认后冻结本次候选代码并自查全部变更；在最终代码上运行全量后端测试与打包、前端 lint/typecheck/生产构建、静态契约、Compose 配置，以及适用的真实数据库、E2E、浏览器验收与回归清单，核对设计文档、开发文档、用户更新说明与实际实现同口径。审查发现问题先修复并复跑；涉及用户可见行为的变化必须回到人工复核。
6. **系统部署**：全面审查通过后紧接系统部署。由实施者按[部署手册](doc/system-develop/deployment.md)对本机目标档案做只读核查，说明目标主机、部署目录、端口/域名、数据卷与可能中断，并在已确认范围及授权内备份、构建或更新，完成健康检查、登录、数据持久化等部署验证。没有服务器信息、目标未确定或用户未要求部署时，在本阶段明确记录“未部署”及原因后结束。系统部署是独立阶段，不随版本发布脚本自动发生；备份、TLS、DNS、防火墙与生产数据迁移不自动完成。
7. **版本归档**：系统部署阶段结束后冻结版本、集中收口文档：同步系统设计、开发文档、用户更新说明与 `CHANGELOG.md`，在实现指南与测试报告中补齐最终计数、产物、人工复核结论及实际部署或未部署记录；将进行中的实现指南与测试报告移入 `doc/history-version/`，清理原型与临时报告。归档只改文档时运行文档钩子、静态契约与 `git diff --check`；若发现必须改代码或测试，退回实现与全面审查，并重新确认部署状态。
8. **版本发布**：人工复核已确认、全面审查通过、系统部署阶段已有结论且版本归档提交完成后，发布是已长期授权的自动收尾：推送当前版本分支，创建并推送 annotated tag，从对应 `CHANGELOG.md` 生成 GitHub Release，合回集成分支并核对远端与 CI，不再另行请示。慕斯模板合回 `admin-penal`，不合并旧 `main`；派生项目自动发布并合回自己的 `main`。远端功能分支不自动删除，仓库可见性与保护规则仍需单独授权。

## 文档导航

| 想了解 | 先读 |
|---|---|
| 协作协议、分支与发布、文档权威归属 | [AGENTS.md](AGENTS.md) |
| 当前业务语义与设计真源 | [数据字典](doc/system-design/01-data-dictionary.csv)、[页面设计](doc/system-design/02-page-design.md)、[业务流程](doc/system-design/03-business-flow.md)、[权限矩阵](doc/system-design/04-permission-matrix.csv) |
| 工程机制、前后端约定、新增业务接入 | [项目开发指南](doc/system-develop/project-development.md) |
| 测试分层、当前质量水位与自动化边界 | [测试策略](doc/system-develop/testing-strategy.md)、[e2e/README.md](e2e/README.md) |
| 部署目标、Compose、初始化与排障 | [部署手册](doc/system-develop/deployment.md) |
| 人工验收、上线放行与本地重建 | [回归清单](doc/system-develop/regression-checklist.md)、[上线检查](doc/system-develop/go-live-checklist.md)、[本地重建手册](doc/system-develop/local-rebuild.md) |
| 版本历史与面向用户的更新 | [CHANGELOG.md](CHANGELOG.md)、[releaseNotes.ts](frontend/src/config/releaseNotes.ts)、`doc/history-version/` |

## 质量与许可

- 自动化入口：`python e2e/run.py static -v`、`cd backend && mvn -B -ntp test`、`cd frontend && npm run lint && npm run typecheck && npm run build:prod`。当前计数、棘轮上限、真实 HTTP 场景与尚未自动化的验收边界只维护在[测试策略](doc/system-develop/testing-strategy.md)。
- 人工复核是版本交付的硬门禁；单测、静态契约、真库 HTTP、浏览器与容器证据分别记录，不用一种结果冒充另一种。已发布 `v0.1.0` 的冻结记录见[归档测试报告](doc/history-version/test-report/v0.1.0-test-report.md)。
- 代码以 [MIT License](LICENSE) 发布。若依 RuoYi / RuoYi-Vue 及第三方依赖保留各自许可；默认头像是用户为本项目提供的照片，派生项目可按自身品牌与版权要求替换。
