# 慕斯 · Mousse

> **Cocoa 的后台管理领域模板，可直接运行，也可用来派生新后台项目。** 慕斯把文档体系、阶段门控、Task 工作流、技能、钩子、CI、静态契约与 E2E 治理资产沉淀在可运行的后台基座上；基于若依 RuoYi v3.9.2 前后端分离版构建，保留成熟原生能力，重新整理品牌、皮肤、明暗与通用组件，并用一个小而完整的「示例工单」示范业务流程、角色权限和自定义数据范围。

- **版本**：`0.2.0`（开发中）
- **作者 / 维护**：SpeakingBottle
- **许可**：MIT（见 [LICENSE](LICENSE)）
- **技术栈**：Spring Boot 4.0.8 · Java 17 · MyBatis · Redis · MySQL 8 ｜ Vue 3.5 · TypeScript · Element Plus 2.13 · Pinia · Vite 6

> 慕斯不是某个业务系统的发行版，也不包含任何企业内部功能、客户数据或生产配置。模板自身保留原创慕斯品牌、示例工单与工程治理资产；从模板派生新项目时，先运行 [`project-init`](.agents/skills/project-init/SKILL.md) 更换默认品牌、版权、文案与元数据，再以新项目身份迭代。模板仓库本身不在自身执行初始化。`backend/` 内的 Maven 子模块名称沿用若依上游，`--ms-` 令牌与 `com.ruoyi` 包名是内部技术标识，不要求随新品牌改名。

## 特性

- **五套皮肤 × 亮暗两档**：经典沿用 Element Plus 原生蓝与卡片外观；琥珀、青岚、绯霞、靛蓝四套装饰皮肤各有亮色 / 暗色低对比柔光矢量背景、深色侧栏和适当浮起的卡片——琥珀是奶油白/深可可上的暖光与柔焦丝缎褶皱，青岚是浅绿/墨绿上的柔焦色场与极淡山脊线，绯霞是粉白/深玫紫上的玫粉淡紫丝缎褶皱，靛蓝是蓝白/深海蓝上的斜向柔焦冷光束；默认登录页与锁屏为中性雾光底。页面布局与主题设置机制对齐质量审核系统：管理页统一报头与筛选带、表格卡片面与吸顶表头、筛选/卡片投影；外观支持跟随系统、浅色、深色三态并记忆在本机，切换皮肤时侧栏标识、登录卡标识与浏览器标签页图标同步更新，尊重 `prefers-reduced-motion`。
- **简洁品牌资产**：五枚标识统一为圆角底板加单色内芯（默认蓝底白色 M，装饰皮肤依次为四角星、叶片、浆果、水滴），favicon 与默认标识同源；全站加载与首屏加载改为一笔圆头波纹；空态统一为中性叠放的表格卡片插画（背卡、圆点与虚线行、落影），不再使用杯子等具象造型；全部为仓库内可编辑的 SVG / CSS。
- **通用后台**：保留用户、角色、菜单、部门、岗位、字典、参数、通知公告，以及在线用户、定时任务、数据监控、服务监控、缓存监控、操作日志与登录日志；用户管理按组织树展示“部门/科室/角色”，支持按科室子树与角色叠加筛选且导出沿用条件；已下线系统工具（表单构建 / 代码生成 / 系统接口）及其菜单、授权与数据表，参数设置只保留实际生效的 7 项参数，基线内置数据按慕斯口径改写（默认管理员工号 `B0001`、昵称「慕斯」，根部门「慕斯科技」；基线不预置多级组织或额外示例工号，示例模块增量为三个演示角色各预置一名内置人员 `B0002`–`B0004`，便于直接跑通工单流程）。
- **统一排序与人员展示**：所有列表的时间、日期与人员列支持升序/降序，人员按姓名拼音排序，重置筛选即清除排序；登录凭据字段统一称「工号」，人员展示统一为「昵称+工号」（如「慕斯B0001」「张三B0002」），主数据、角色成员与读者明细保留工号、昵称两列；对应数据库列与接口字段统一为 `employee_id` / `employeeId`，不再使用 `user_name` / `userName` 表示工号（`user_id` 仍是自增主键）。新增用户时工号可留空，由后端按 `B0001` 起顺序自动分配（内置人员占用到 `B0004`，后续从 `B0005` 开始）；也可显式填写自定义工号，编辑不可清空。排序、人员展示与默认工号均为默认设计规则，新功能按 `AGENTS.md` 自动遵守。
- **顶栏与个人体验**：右侧新增「操作指南」（新标签页打开独立 `/guide` 整页，支持目录与检索）、菜单搜索、公告铃铛（已读 / 全部已读）、主题皮肤抽屉、全屏、锁屏、更新日志、个人中心；登录与注册为居中单卡且不写项目介绍，侧栏页脚只显示「系统版本 vX.Y.Z」。
- **克制的欢迎首页**：欢迎块精简为问候、当前皮肤标识、版本与主题入口；快捷入口与质量审核系统一致为一排白色胶囊，按当前工号可见菜单取候选并支持个人配置（点选、拖动排序、改名、最多 12 个、恢复默认）；不再包含「模板特性」；不调用任何业务统计接口。
- **示例工单**：独立的 `ruoyi-demo` Maven 模块与前端 `views/demo/ticket`。列表页对齐质量审核系统：页面级“新建工单”在报头右上角，筛选带用公共栅格，表格与分页直接复用原生组件和公共样式，不设工具栏、无“刷新列表”或列设置，进入/搜索/重置/翻页/动作成功自动刷新，空态与错误重试齐全；包含提交、编辑、取消、受理、驳回、完成六个操作，状态机、时间线、表单校验、按钮权限、并发受理冲突与三种角色数据范围；是新增业务模块的参考实现。
- **最小通用部署**：从源码构建 MySQL 8、Redis 7、后端与前端 Nginx 四个容器，配置全部来自环境变量。
- **工程门禁与治理资产**：后端 JUnit 5 + Mockito 单测/打包/覆盖率汇总；前端 ESLint 与 vue-tsc 棘轮、生产构建；文档钩子、五项静态契约（版本、SQL、权限四方、设计系统、Vue SFC）、模板初始化自测与卫生扫描；模板自测在收尾后的临时新项目里真实执行 Maven 与 npm 完整构建；CI 另有 `local-e2e` job 用一次性 MySQL 8 / Redis 7 运行原生基线与示例工单两个真实 HTTP 场景；中文变更日志、完整开发/测试/部署/上线文档、可复跑本地 HTTP 生命周期脚本与归档体制。
- **技能与初始化**：`.agents/skills/` 随仓库受版本控制，含 `project-init`（新项目两阶段初始化：换品牌 → 收尾生成项目文档，清理模板入口、示例模块与操作指南，保留首页）、`system-design`（需求设计四件套与实现指南）、`local-dev-runbook`（本地启停排障）、`leader-code-review`（用户明确触发的一次性验收评审）。

## 从模板派生新后台项目

慕斯既可以作为默认后台直接运行体验，也可以作为新项目的骨架：

1. 在独立副本/派生仓库中工作，不在慕斯模板源仓库直接改造成某个业务项目。
2. 阅读并触发 `.agents/skills/project-init/SKILL.md`：访谈中文名、英文帕斯卡名、slug、定位、版权人/年份与品牌资产安排（示例模块与操作指南固定清理，生成基线只保留超级管理员 B0001/admin 角色与根部门，首页保留）。
3. 确认方案后运行品牌初始化器（先不加 `--apply` 预检；示例值替换为访谈结果）：

   ```bash
   python .agents/skills/project-init/scripts/init_project.py --root . \
     --zh-name "新项目" --en-name NewProject --slug newproject --author "版权人" --year 2026 --apply
   ```

   第一阶段只做机械、可复核的替换：品牌/版权/年份、`Mousse*` 组件目录与 `mousseLoading`/`login-mousse.svg`/`mousse_v0.1.0.sql` 等路径、CHANGELOG 重置，并在 `.agents/skills/project-init/.init-state.json` 记录一次性收尾身份；`.template-version` 与模板清单随即移除，脚本拒绝覆盖已初始化项目。
4. 访谈得到一句话定位与登录品牌语后运行收尾器（先预检，确认后 `--apply`）：

   ```bash
   python .agents/skills/project-init/scripts/finalize_project.py --root . \
     --summary "面向某类团队的核心业务后台" --tagline "一句面向用户的品牌语" --release-date 2026-12-25 --apply
   ```

   收尾器在写入前完成全部锚点校验与残留预检，然后一次性：生成项目专属 `README.md`、`AGENTS.md`、`releaseNotes.ts`、Issue/PR 模板、进行中的实现指南与测试报告骨架；把 `package.json` 描述改成项目初稿；**保留首页**（精简欢迎块与可配置快捷入口，标题随新品牌替换）；**清理示例模块**（`ruoyi-demo` 前后端、父/启动模块 POM 依赖、示例增量 SQL、`e2e/demo_ticket_lifecycle.py`、`e2e/native_baseline_lifecycle.py` 与 `run.py` 场景登记、类型出口、镜像与 Compose 引用）和**操作指南**（独立页面、顶栏入口与 `/guide` 路由）；把示例原始设计移到 `doc/examples/demo-ticket/` 并在 `doc/system-design/` 建立空表头与待办提纲；改写 `doc/system-develop/` 中的模板条件说明；移除一次性初始化技能、`check_template.py`、CI 模板任务与 Issue 外链配置。默认不传 `--release-date` 时取当天日期。 收尾器同时通过 `sanitize_baseline_sql` 清理生成的 `backend/sql/ry_20260417.sql`：除超级管理员 `B0001` 外的示例用户、除 `admin` 外的普通/示例角色、除根部门外的示例部门及相应绑定授权全部移除，工号序列归位到下一个 `B0002`；不连接已有数据库。
5. 审阅生成的文档与界面文案，按 README「初始化待办」安排原创 Logo/背景/加载与空态资产（需项目提供或后续设计，机械改名不等于品牌换新）、真实需求设计、首页与帮助页面按需调整、部署验收；检查通过后提交 `初始化：<项目名> 项目骨架`。

模板初始化自测由 `python .agents/hooks/check_template.py .` 实际把仓库复制到临时目录完成两阶段模拟：先初始化为“杏子 / Apricot”，再生成“面向社区运营团队的活动筹备与协作后台”的项目文档并收尾；断言预检不写入、身份/文案/骨架正确、模板入口与 CI 模板任务清零、旧品牌与模板机制残留为零、钩子与静态契约仍通过、重复初始化/收尾被拒绝。追加 `--with-build` 时还会在收尾后的临时新项目里真实执行 `mvn -B -ntp package`、`npm ci`、`npm run lint`、`npm run typecheck`、`npm run build:prod` 并断言可运行 jar 与生产构建产物；CI `template-selftest` 始终带该参数运行。已归档的模板自身版本报告在第一阶段保持只读，收尾时从生成项目清空文件但保留归档目录，不继承给新项目。收口实测该项自测 158 项通过。

## 预览与体验

1. 登录后先试用右上角「主题皮肤」：切换五套皮肤以及跟随系统 / 浅色 / 深色三态，查看首页、登录页与报头/筛选带/表格背景是否足够克制；退出或锁屏可看默认雾光底与装饰皮肤的柔光背景。
2. 在「系统管理 → 部门管理」维护真实组织（例如一级部门下建科室），再到「系统管理 → 用户管理」查看部门/科室/角色列，按科室树、角色叠加搜索并观察重置与导出；基线只有根部门时属保底展示，需先维护下级部门才能看出科室差异。顶栏铃铛可查看公告已读；管理员可在「系统管理 → 通知公告」查看某条公告的已读人员；在用户、工单、日志等列表点时间列或人员列表头可查看升序、降序与重置。
3. 模板预置四名内置人员，初始口令均沿用上游公开默认值 `admin123`，首次登录后请立即修改；直接换号即可体验完整工单流程：
   - `B0002` 张三（示例申请人，`demo_requester`）：仅见本人；可新建、编辑本人待受理工单、取消；
   - `B0003` 李四（示例处理人，`demo_handler`）：可见待受理池；可受理并完成自己受理的处理中工单；
   - `B0004` 王五（示例主管，`demo_manager`）：可见全部；可驳回待受理工单并必须填写原因；
   - `B0001` 慕斯（`admin` 超级管理员）：全部可见；可代办受理、驳回、完成与取消任何待受理单，但**编辑仍严格限申请人本人**。
   也可以 `B0001` 在「系统管理 → 用户管理」新增人员时把工号留空，验证系统依次自动分配 `B0005`、`B0006`。
4. 同一张待受理工单由两个浏览器窗口同时受理，只有一位成功，另一位收到状态冲突并自动刷新。

## 目录结构

```text
.
├── backend/                         # 后端多模块根目录（Maven 聚合）
│   ├── pom.xml                      # 聚合 + 依赖版本管理（0.1.0）
│   ├── ruoyi-admin/                 # 启动模块：Web 入口与原生控制器（保留上游模块名）
│   ├── ruoyi-framework/             # 安全、数据源、AOP、Redis 等框架配置
│   ├── ruoyi-system/                # 原生系统管理领域、Mapper 与 Service
│   ├── ruoyi-quartz/                # 定时任务
│   ├── ruoyi-common/                # 通用工具、注解、异常与基础领域
│   ├── ruoyi-demo/                  # ★ 慕斯新增：独立示例工单模块（com.ruoyi.demo）
│   └── sql/
│       ├── ry_20260417.sql          # 若依原生基线（含 sys_notice_read）
│       ├── quartz.sql               # Quartz 原生表
│       └── mousse_v0.1.0.sql        # 幂等示例模块增量：表、4 组字典、3 个角色、菜单与授权
├── frontend/                        # 前端（Vue 3 + TypeScript + Vite）
│   ├── src/api/demo/ticket.ts       # 示例工单接口
│   ├── src/views/demo/ticket/       # 示例工单列表、表单弹窗、详情抽屉、动作对话框
│   ├── src/config/skins.ts          # 皮肤单一来源
│   ├── src/assets/{logo,images,styles}
│   ├── src/views/{login,register,lock,index}.vue
│   └── src/views/system, src/views/monitor
├── deploy/
│   ├── docker-compose.yml           # MySQL 8 + Redis 7 + 后端 + 前端 Nginx
│   ├── .env.example                 # 环境变量示例（仅占位值）
│   ├── backend/Dockerfile
│   ├── frontend/{Dockerfile,nginx.conf}
│   ├── config/application.yml       # 容器外置配置
│   └── mysql/conf.d/client-charset.cnf
├── doc/
│   ├── system-design/               # 数据字典、页面设计、业务流程、权限矩阵
│   ├── system-develop/              # 开发指南、测试策略、技术债、回归清单、本地重建、部署、上线检查
│   └── history-version/             # 已归档版本：implementation-guide/v0.1.0-implementation-guide.md、test-report/v0.1.0-test-report.md
├── e2e/
│   ├── run.py                       # static 静态契约 / local 真服务场景统一入口
│   ├── *_contract.py                # 版本、SQL、权限四方、前端设计系统静态契约
│   ├── vue_sfc_check.cjs            # Vue 官方编译器模板结构点检
│   ├── lib.py                       # 标准库 HTTP 客户端
│   ├── native_baseline_lifecycle.py # 专用测试实例的原生后台真实 HTTP 回归（工号/排序/科室角色筛选）
│   └── demo_ticket_lifecycle.py     # 专用测试实例的示例工单真实 HTTP 生命周期回归
├── .agents/
│   ├── skills/                      # project-init（品牌/收尾两阶段） / system-design / local-dev-runbook / leader-code-review
│   └── hooks/                       # 版本标注、CSV、模板两阶段自测与钩子自测
├── .template-version                # 模板源状态（新项目初始化后移除）
├── .template-manifest.json          # 默认可替换品牌值、初始化器与收尾器入口
├── AGENTS.md
├── CHANGELOG.md                     # 中文工程变更日志
└── .github/workflows/ci.yml         # 后端、前端、仓库门禁、模板自测、卫生扫描与发布一致性
```

## 快速开始

### 1. 环境要求

| 组件 | 版本 |
|---|---|
| JDK | 17 及以上 |
| Maven | 3.9+ |
| Node.js / npm | 22 / 10+（项目使用 `package-lock.json`，CI 用 `npm ci`） |
| MySQL | 8.0+，字符集 `utf8mb4` |
| Redis | 6+（开发与 CI 单测不需要连接真实 Redis；启动后端需要） |

### 2. 初始化数据库

先创建库，再按顺序在**同一个库**执行三份脚本（也可直接使用 Docker Compose 自动初始化）：

```bash
mysql -uroot -p -e "CREATE DATABASE IF NOT EXISTS mousse DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;"
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/ry_20260417.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/quartz.sql
mysql -uroot -p --default-character-set=utf8mb4 mousse < backend/sql/mousse_v0.1.0.sql
```

- 示例增量脚本可重复执行：表使用 `CREATE TABLE IF NOT EXISTS`，字典与角色按唯一语义判断，菜单固定在 `2000–2008`，授权按 `role_key + menu_id` 去重。
- 示例增量预置 `demo_manager`、`demo_handler`、`demo_requester` 三个角色、菜单授权及各自一名内置示例人员：`B0002` 张三、`B0003` 李四、`B0004` 王五。人员按 `employee_id` 判重幂等插入并绑定对应角色，不写入演示工单、真实口令明文或其他组织；初始口令散列复用基线公开占位值。
- 基线来自若依官方 SQL 并已按慕斯口径清洗：只保留原生 `sys_*`、定时任务表与工号序列表 `sys_employee_sequence`，仅内置 `admin`（超级管理员）一个角色、根部门「慕斯科技」与管理员工号 `B0001`（昵称「慕斯」）；已删除 `common` 普通角色及其全部菜单授权。系统工具（表单构建 / 代码生成 / 系统接口）及其菜单、按钮、授权与生成表均已移除，参数设置只保留运行时实际读取的 7 项参数，基线不包含演示人员、部门树或业务数据。
- 内置人员工号为 `B0001`（慕斯，超级管理员）及示例增量的 `B0002`–`B0004`（张三/李四/王五，分别对应示例申请人/处理人/主管）；新增用户不填工号时由数据库事务序列依次生成后续 `Bnnnn`。初始口令沿用上游公开默认值 `admin123`。**首次登录后请立即修改密码**；用于非本地环境前请先在数据库中替换这些口令散列。

### 3. 启动后端

后端读取以下环境变量（均为通用配置，无真实密钥入库）：

| 变量 | 说明 | 本地默认 |
|---|---|---|
| `SERVER_PORT` | HTTP 端口 | `8080` |
| `DB_URL` | JDBC URL，库名为 `mousse` | `jdbc:mysql://localhost:3306/mousse?...` |
| `DB_USERNAME` / `DB_PASSWORD` | 数据库账号与口令 | `root` / 空 |
| `REDIS_HOST` / `REDIS_PORT` / `REDIS_DATABASE` | Redis 连接 | `localhost` / `6379` / `0` |
| `REDIS_PASSWORD` | Redis 口令 | 空 |
| `JWT_SECRET` | JWT 签名密钥，建议至少 64 位随机字符 | 空（必须设置） |
| `MOUSSE_UPLOAD_PATH` | 上传目录 | `/home/mousse/uploadPath` |
| `LOG_PATH` | 日志目录 | `/home/mousse/logs` |

Bash 示例：

```bash
export DB_URL='jdbc:mysql://localhost:3306/mousse?useUnicode=true&characterEncoding=utf8&zeroDateTimeBehavior=convertToNull&useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Shanghai'
export DB_USERNAME=root
export DB_PASSWORD='你的本地数据库口令'
export REDIS_HOST=127.0.0.1 REDIS_PORT=6379 REDIS_DATABASE=0 REDIS_PASSWORD=''
export JWT_SECRET="$(openssl rand -base64 72 | tr -d '\n')"

cd backend
mvn -B -ntp -DskipTests package
java -jar ruoyi-admin/target/ruoyi-admin.jar
```

Windows PowerShell 可用 `$env:DB_URL='...'` 等同名变量。接口前缀为 `http://localhost:8080`，验证码接口 `GET /captchaImage` 可用来确认启动成功。

### 4. 启动前端

```bash
cd frontend
npm ci
npm run dev
```

开发服务器把 `/dev-api` 代理到 `vite.config.ts` 中的 `baseUrl`（默认 `http://localhost:8080`）。如后端不在本机 8080，请改为实际地址后重启 Vite。

常用脚本：

```bash
npm run lint          # ESLint（0 error；存量 warning 由 --max-warnings 棘轮控制）
npm run typecheck     # vue-tsc 类型错误数棘轮（见下）
npm run build:prod    # 生产构建到 frontend/dist
npm run preview       # 本地预览构建产物
```

## Docker Compose 部署

`deploy/` 提供最小四服务编排：`mousse-mysql`、`mousse-redis`、`mousse-backend`、`mousse-frontend`。**所有镜像均从源码构建**，不需要预构建离线包。

```bash
cd deploy
cp .env.example .env
# 编辑 .env：为 MYSQL_ROOT_PASSWORD、MYSQL_PASSWORD、REDIS_PASSWORD、JWT_SECRET 填入强随机值
docker compose up -d --build
docker compose ps
```

- 默认访问 `http://localhost:8088`（由 `HTTP_BIND` / `HTTP_PORT` 调整）。
- 首次创建 MySQL 数据卷时按 `01-ry_20260417.sql` → `02-quartz.sql` → `03-mousse_v0.1.0.sql` 自动初始化。修改初始化 SQL 后需删除旧卷才会重新导入：`docker compose down -v`（会清空本地数据，请先备份）。新脚本初始化为 `B0001`–`B0004` 并移除普通角色；此前创建的旧卷不会自动改名、删角色或补内置人员，可备份后在可丢弃的本地旧库重建或手工迁移，正式环境勿直接删卷。
- `mousse-backend` 以非 root 用户 `mousse` 运行，上传与日志使用命名卷；配置通过只读 `deploy/config/application.yml` 与 `.env` 外置，仓库不含真实密钥。
- 前端 Nginx 只对外暴露 80：SPA 回落 `/index.html`，`/prod-api/` 反代后端并去掉前缀，单次请求上限 40 MB。后端 `/profile/**` 当前为匿名可读，因此 Nginx 仅放行 `/profile/avatar/` 的只读头像访问，其余附件直链返回 403；附件上传/下载接口仍走登录鉴权。
- 占位值不可直接用于公网；请勿提交填写后的 `.env`。仅需 `docker compose --env-file .env.example config` 可在不启动守护进程时校验编排渲染。
- 本仓库只做模板初始化和最小部署，不包含自动升级、回滚、备份或组织初始化脚本。

## 示例工单：如何作为二次开发范本

### 后端模块接入

1. 在 `backend/` 新建独立 Maven 模块（可复制 `ruoyi-demo/pom.xml`），只依赖 `ruoyi-common` / `ruoyi-system`；包名放在 `com.ruoyi.<你的模块>`，不要修改原生模块。
2. 在 `backend/pom.xml` 的 `dependencyManagement` 和 `modules` 中登记模块，并在 `backend/ruoyi-admin/pom.xml` 增加依赖。应用启动类在 `com.ruoyi` 根包，Spring 与 `@MapperScan("com.ruoyi.**.mapper")` 会自动覆盖；Mapper XML 放在 `src/main/resources/mapper/<模块>/` 即命中 `classpath*:mapper/**/*Mapper.xml`。
3. 参考 `ruoyi-demo` 的分层：请求 DTO 只接收可写字段；实体不直接返回；VO 的 Long 标识直接声明为 Java `String` 并构造时转换，确保 Jackson 3 下 JSON 输出字符串、避免 JavaScript 精度丢失；业务错误用独立异常与服务层显式数据范围，状态变更使用带原状态与归属条件的 SQL 并检查影响行数。
4. 在 `backend/sql/` 增加幂等脚本，按 `role_key`、固定菜单区间或权限标识写入菜单与授权；不要在业务模块中硬编码角色自增 ID。

### 前端模块接入

1. 在 `frontend/src/types/api/<模块>/` 定义与后端 VO 对应的类型，在 `frontend/src/api/<模块>/` 封装请求；在 `frontend/src/types/api/index.ts` 导出。
2. 页面放在 `frontend/src/views/<模块>/`，组件路径与 `sys_menu.component` 一致（示例为 `demo/ticket/index`）。路由由后端 `/getRouters` 动态生成，不在前端静态路由写死业务菜单。
3. 按钮使用若依原生 `v-hasPermi="['模块:资源:动作']"`；数据范围、状态与归属仍以后端为准。列表优先复用 `MousseEmpty`、`DictTag`、`Pagination` 与 `v-loading`（已替换为慕斯漩涡）。

### 新增皮肤

1. 在 `frontend/src/config/skins.ts` 的 `SKINS` 添加一项：主色 `primary`、徽记 `mark`、亮/暗背景 `background` / `backgroundDark`、缩略图、侧栏毛玻璃叠层与窄窗口渐变。
2. 以 1600×1000 `viewBox` 绘制两张同母题 SVG，放在 `frontend/src/assets/images/skins/`，不引用位图或外链。
3. 皮肤规则只命中 `html[data-skin]:not([data-skin='default'])`；默认经典不铺底、不改原生蓝。暗色请复用 `handleThemeStyle` 的文本提亮与填充色令牌，不在样式里硬编码颜色。

### 示例角色绑定

示例增量已为三个演示角色各绑定一名内置人员（`B0002` 张三、`B0003` 李四、`B0004` 王五）；也可在「系统管理 → 角色管理」修改或新增角色并勾选对应菜单与按钮，再用自动生成的工号在「用户管理」绑定角色。示例授权：

| 角色键 | 菜单 / 按钮权限 | 数据范围 |
|---|---|---|
| `demo_manager` | `demo:ticket:list` `query` `reject` | 全部 |
| `demo_handler` | `demo:ticket:list` `query` `accept` `complete` | 待受理池 + 本人受理 |
| `demo_requester` | `demo:ticket:list` `query` `add` `edit` `cancel` | 仅本人申请 |

完整字段、状态迁移、异常码与权限矩阵见 [数据字典](doc/system-design/01-data-dictionary.csv)、[页面设计](doc/system-design/02-page-design.md)、[业务流程](doc/system-design/03-business-flow.md)、[权限矩阵](doc/system-design/04-permission-matrix.csv)。

## 质量与已知边界

```bash
cd backend && mvn -B -ntp test                 # 后端单测（原生工号/排序/展示定制 + 示例工单策略与服务），共 40 项
cd frontend && npm ci && npm run lint && npm run typecheck && npm run build:prod
cd deploy && docker compose --env-file .env.example config
```

- 后端 40 个单测覆盖默认工号格式/解析/展示、排序白名单/拼音、原生用户新增的自动分配/跳过占用/显式推进/序列失败拒绝，以及示例工单策略归属/终态/编号重试/冲突不写日志等。静态契约不连服务。CI `local-e2e` 每次用一次性 MySQL 8 / Redis 7 运行真实 HTTP 回归：原生基线 28 项断言（默认与显式工号、拼音/工号排序、科室子树与角色叠加）和示例工单 19 项断言（主链、越权、终态、并发）；本地复跑见 [e2e/README.md](e2e/README.md)。用户已完成本版人工复核并确认；浏览器自动 E2E 与 Docker 四容器实跑仍列技术债，详见[测试策略](doc/system-develop/testing-strategy.md)与[技术债](doc/system-develop/tech-debt.md)。
- 前端类型检查保留若依原生页面的存量类型债务（169 条，基线 169），使用只降不升的棘轮基线（`frontend/typecheck-baseline.json`）；ESLint 当前 0 error / 247 warning（上限 252）。新增或重写的慕斯代码应为 0 error；后续收敛计划与未验证边界见[技术债](doc/system-develop/tech-debt.md)。
- 仅提供桌面浏览器后台，无独立移动端 H5 或微信入口；窄窗口使用抽屉侧栏与横向可滚动表格。
- 不提供离线升级包、回滚账本、企业组织初始化、业务看板、AI 配置或第三方登录；需要这些能力时请作为独立模块扩展。
- 本仓库只包含源码、治理资产与部署文件，不含真实凭证或私有资料。发布、推送与 GitHub 仓库设置由维护者审核后手动执行。

## 贡献与许可

- 开发约定、交互协议、DoD 与红线见 [AGENTS.md](AGENTS.md)；开发机制、技能/钩子/E2E/文档职责见[开发指引](doc/system-develop/project-development.md)；模板修改约束见 [AGENTS.md](AGENTS.md)。
- 变更记录见中文 [CHANGELOG.md](CHANGELOG.md)；版本号在 `frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts`、`frontend/package.json` 与 `backend/pom.xml` 保持一致，模板源 `.template-version` 同步。面向使用者的精简更新说明由 `releaseNotes.ts` 提供；v0.1.0 的最终实现与验证证据归档于 `doc/history-version/`。
- 代码以 [MIT License](LICENSE) 发布，Copyright (c) 2026 SpeakingBottle。派生新项目由 `project-init` 两阶段替换版权人、默认品牌与模板说明，原创品牌美术仍需项目提供；上游若依 RuoYi / RuoYi-Vue 采用 MIT License，Element Plus、Vue、Vite 等依赖保留各自许可与版权归属。
