# 慕斯 · Mousse

> **Cocoa 的后台管理领域模板**：一套可直接运行、也可派生新后台项目的 Spring Boot + Vue 工程基底。它保留并整理若依的通用后台能力，内置统一视觉与交互规范、文档体系、开发工作流、初始化工具和测试门禁，让团队把精力放在自己的特色业务上。

- **版本**：`0.2.0`（开发中；已发布版本与验证证据见 [CHANGELOG.md](CHANGELOG.md) 和 `doc/history-version/`）
- **作者 / 维护**：SpeakingBottle · **许可**：MIT（见 [LICENSE](LICENSE)）
- **技术栈**：Spring Boot 4.0.8 · Java 17 · MyBatis · Redis · MySQL 8 ｜ Vue 3.5 · TypeScript · Element Plus 2.13 · Pinia · Vite 6
- **先读哪篇**：文档职责、按任务选读与协作规则统一见 [AGENTS.md](AGENTS.md)；常用入口见下方「文档导航」。

慕斯不是某个业务系统的发行版，不含真实客户数据、内部地址或生产密钥。模板源保留慕斯品牌与小而完整的示例工单；派生项目通过 [`project-init`](.agents/skills/project-init/SKILL.md) 更换品牌、生成项目文档并清理示例，不需要也不应该在模板源上执行初始化。

## 能做什么

| 方向 | 已具备的能力 |
|---|---|
| 通用后台 | 用户、角色、菜单、部门、岗位、字典、参数、通知公告及已读、操作/登录日志、在线用户、定时任务、数据与服务监控；下线表单构建、代码生成、系统接口及其菜单、表和数据表 |
| 统一设计 | 经典、琥珀、青岚、绯霞、靛蓝五套皮肤，均支持亮暗与跟随系统；统一报头、筛选带、卡片表格、加载、空态、居中单卡登录与可配置快捷入口的欢迎首页；默认用户头像为晚霞山居照片，个人上传的头像优先 |
| 默认业务规则 | 登录凭据统一称「工号」；人员按「昵称+工号」展示，顶栏只显示昵称；新用户工号留空时由数据库事务序列自动分配，显式工号推进序列且历史工号不复用；人员/时间/日期列可排序，人员按姓名拼音排序 |
| 示例工单 | 独立 `ruoyi-demo` 与 `views/demo/ticket`，用最小完整流程示范三角色数据范围、提交到完成的六种操作、表单校验、权限、时间线、防重复提交与并发受理冲突；只是接入参考，不是模板验收的复杂度目标 |
| 工程治理 | 需求四件套与 Task 工作流、人工复核硬门禁、初始化与收尾工具、中文变更日志、开发/测试/部署/上线文档、JUnit 单测、ESLint/类型棘轮、静态契约、真库 HTTP 回归与 CI |
| 最小部署 | `deploy/` 提供源码构建的 MySQL 8、Redis 7、后端与 Nginx 四服务 Compose、环境变量占位；初始化访谈会了解部署目标，详见[部署手册](doc/system-develop/deployment.md) |

## 快速开始

前置：JDK 17+、Maven 3.9+、Node.js 22 与 npm 10+、MySQL 8.0+、Redis 6+。数据库字符集 `utf8mb4`。完整本地启停与排障见[本地重建手册](doc/system-develop/local-rebuild.md)。

### 1. 准备数据库

创建空库后，在同一库按顺序执行三份脚本：

```bash
mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS mousse DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/ry_20260417.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/quartz.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/mousse_v0.1.0.sql
```

- `ry_20260417.sql` 是清洗后的若依基线，只内置管理员 `B0001`（昵称「慕斯」，角色 `admin`）与根部门；`quartz.sql` 建定时任务表。
- `mousse_v0.1.0.sql` 是示例模块幂等增量：建示例表，写字典、三角色、菜单授权，并预置 `B0002` 张三（申请人）、`B0003` 李四（处理人）、`B0004` 王五（主管）。可重复执行。**文件名属于已发布脚本标识，不随产品版本改名。**
- 内置人员初始口令沿用上游公开占位值 `admin123`，只适合本地体验；首次登录立即改密，任何非本地环境上线前必须替换散列并完成[上线检查](doc/system-develop/go-live-checklist.md)。

### 2. 启动后端

| 变量 | 用途 | 本地默认 / 说明 |
|---|---|---|
| `SERVER_PORT` | HTTP 端口 | `8080` |
| `DB_URL` / `DB_USERNAME` / `DB_PASSWORD` | 数据库连接 | 库名 `mousse`；本地 `root`，口令按本机设置 |
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_DATABASE` / `REDIS_PASSWORD` | Redis 连接 | `localhost` / `6379` / `0` / 空 |
| `JWT_SECRET` | JWT 签名密钥 | 空值不可用，至少 64 位随机字符 |
| `MOUSSE_UPLOAD_PATH` / `LOG_PATH` | 上传与日志目录 | 本机有写权限的目录 |

```bash
export DB_URL='jdbc:mysql://localhost:3306/mousse?useUnicode=true&characterEncoding=utf8&zeroDateTimeBehavior=convertToNull&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai'
export DB_USERNAME=root DB_PASSWORD='你的本地数据库口令'
export REDIS_HOST=127.0.0.1 REDIS_PORT=6379 REDIS_DATABASE=0 REDIS_PASSWORD=''
export JWT_SECRET="$(openssl rand -base64 72 | tr -d '\n')"
cd backend
mvn -B -ntp -DskipTests package
java -jar ruoyi-admin/target/ruoyi-admin.jar
```

`GET http://localhost:8080/captchaImage` 返回 HTTP 200 可确认启动成功。Windows PowerShell 使用同名 `$env:变量='值'`；真实口令只留在本机环境，不写入仓库。

### 3. 启动前端

```bash
cd frontend
npm ci
npm run dev
```

开发服务器将 `/dev-api` 代理到 `vite.config.ts` 的 `baseUrl`（默认 `http://localhost:8080`）；后端地址不同时修改后重启。常用脚本：`npm run lint`、`npm run typecheck`、`npm run build:prod`、`npm run preview`。

### 4. 体验路径

1. 用 `B0001` / `admin123` 登录，右上角「主题皮肤」切换五套皮肤与跟随系统/浅色/深色，查看首页、登录、锁屏及个人中心。
2. `B0002` 新建并提交工单；`B0003` 在待受理池受理并完成；`B0004` 查看全部并填原因驳回待受理单；管理员可代办动作但不能越权编辑他人申请。
3. 在「系统管理 → 部门管理/用户管理」维护组织与人员，观察工号留空自动分配、科室子树与角色叠加筛选、列表排序和重置；通知公告里查看已读人员。
4. 同一张待受理工单由两个窗口同时受理，只应一人成功，另一人收到冲突提示并自动刷新。

## Docker Compose（最小通用部署）

```bash
cd deploy
cp .env.example .env    # 本机填写强随机口令与 JWT_SECRET，禁止提交
docker compose up -d --build
docker compose ps
```

只有前端入口对外，默认 `http://localhost:8088`；数据库、Redis、后端端口不发布，Nginx 只放行只读头像直链。仅校验渲染可运行：

```bash
docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet
```

配置项、首次建卷、升级备份边界、初始化服务器信息与上线步骤统一见[部署手册](doc/system-develop/deployment.md)；`config` 通过不等于容器或上线验收通过。

## 从模板派生新项目

1. 在独立副本或派生仓库中操作。阅读并触发 [`.agents/skills/project-init/SKILL.md`](.agents/skills/project-init/SKILL.md) 完成访谈：项目名称/定位/版权、部署目标（是否有服务器、系统与运行环境、域名/TLS 等非敏感信息）与初始化待办。口令、私钥正文不进入对话或仓库。
2. 预检后执行品牌阶段（`--apply` 才写入）：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . \
     --zh-name "新项目" --en-name NewProject --slug newproject --author "版权人" --year 2026
   ```

3. 补充一句话定位与品牌语后预检并执行收尾阶段：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向某类团队的核心业务后台" --tagline "一句面向用户的品牌语" \
     --release-date 2026-12-26 --deploy-target undecided
   ```

4. 收尾器生成项目专属 README、AGENTS、用户更新说明、Issue/PR 模板、设计待办与进行中版本骨架；保留首页，清理示例模块、操作指南、模板历史归档、一次性脚本与模板 CI。若访谈确认已有服务器，可传 `--deploy-target server` 生成仅本机可见的部署目标档案；具体参数与字段见 project-init 技能和部署手册。
5. 审阅生成物，按生成 README「初始化待办」替换原创品牌资产、编写真实设计并完成部署验收。派生项目以 `main` 为集成分支，后续从 `main` 拉 `feature/vX.Y.Z` / `fix/vX.Y.Z`，版本发布后合回 `main`。

模板维护者用 `python .agents/hooks/check_template.py . --with-build` 对“杏子 / Apricot”临时副本跑完整两阶段与真实 Maven/npm 构建；详见[测试策略](doc/system-develop/testing-strategy.md)。

## 文档导航

> 完整职责与按任务选读见 [AGENTS.md ② 文档体系](AGENTS.md)；下表只列最常用入口。

| 想了解 | 先读 |
|---|---|
| 如何协作、分支与发布、部署在流程哪一步、各文档权威归属 | [AGENTS.md](AGENTS.md) |
| 当前系统设计与业务语义 | [数据字典](doc/system-design/01-data-dictionary.csv)、[页面设计](doc/system-design/02-page-design.md)、[业务流程](doc/system-design/03-business-flow.md)、[权限矩阵](doc/system-design/04-permission-matrix.csv) |
| 机制深潜、前端/后端约定、新增业务接入 | [项目开发指南](doc/system-develop/project-development.md) |
| 测试分层、当前质量水位、验收证据 | [测试策略](doc/system-develop/testing-strategy.md)、[e2e/README.md](e2e/README.md) |
| 部署目标、Compose、初始化与排障 | [部署手册](doc/system-develop/deployment.md) |
| 人工验收与上线检查 | [回归清单](doc/system-develop/regression-checklist.md)、[上线检查](doc/system-develop/go-live-checklist.md) |
| 本地建库、启停与重建 | [本地重建手册](doc/system-develop/local-rebuild.md)、[本地运行技能](.agents/skills/local-dev-runbook/SKILL.md) |
| 版本历史与面向用户的更新 | [CHANGELOG.md](CHANGELOG.md)、[releaseNotes.ts](frontend/src/config/releaseNotes.ts)、`doc/history-version/` |

## 质量与贡献

- 自动化检查入口：`python e2e/run.py static -v`、`cd backend && mvn -B -ntp test`、`cd frontend && npm run lint && npm run typecheck && npm run build:prod`。当前计数、棘轮上限、真库 HTTP 场景与尚未自动化的验收边界只维护在[测试策略](doc/system-develop/testing-strategy.md)，不在各文档重复抄写。
- 人工复核是版本交付的硬门禁；自动化不能替代真实浏览器观感、键盘/窄窗与真实部署环境验收。已发布 `v0.1.0` 的冻结实测与已知边界见[归档测试报告](doc/history-version/test-report/v0.1.0-test-report.md)。
- 开发约定、交互协议与红线见 [AGENTS.md](AGENTS.md)；模板源发布后由维护流程自动推分支、tag、GitHub Release 并合回 `admin-penal`。派生项目使用自己的 `main`，两者不混用。
- 代码以 [MIT License](LICENSE) 发布，Copyright (c) 2026 SpeakingBottle。派生初始化会替换版权人与默认品牌；上游若依 RuoYi / RuoYi-Vue 及第三方依赖保留各自许可。默认头像是用户为本项目提供的照片，派生项目可按自己的品牌需要替换。
