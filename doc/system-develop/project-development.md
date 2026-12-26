# 慕斯 项目开发指南（机制与接入规范）

> 文档职责与协作流程以 `AGENTS.md` 为唯一导航；测试规则与验收边界见 `testing-strategy.md`；服务器访谈、私有目标档案和部署步骤见 `deployment.md`。本文只讲慕斯的工程机制、开发约定与新增业务接入清单。

## 一、项目现状与工程资产

<!-- init:replace id="project-dev-intro" -->
慕斯（Mousse）是 Cocoa 的后台管理领域模板：通用后台基座与治理资产可运行，真实业务按独立模块接入。`doc/system-design/` 记录系统设计真源；演示模块只用于展示基座效果，不属于模板契约，初始化时会清理。
<!-- /init:replace -->

- **技术基座**：Spring Boot 4 多模块后端 + Vue 3/TypeScript/Vite 前端，若依原生通用能力保留为系统管理底座；品牌、版权、数据库名与 Compose 服务名已使用本项目身份。
- **内部技术命名**：`--ms-` 令牌、`ms-` 类名、`com.ruoyi` 包与 `ruoyi-*` Maven 子模块是基础技术标识，不要求随品牌改名。
- **视觉资产**：五皮肤、亮暗背景、标识、加载/空态图形为基座基础美术，团队按 README 与设计文档逐步替换为原创资产；默认头像是基座带入的照片，可按项目品牌/版权要求替换 `frontend/src/assets/images/profile.jpg`，已上传头像优先。
- **部署目标**：<!-- init:replace id="deploy-target-note" -->模板源尚未确认部署目标，本机没有已确认的部署目标档案；未执行真实部署，确认服务器情况后再按部署手册推进。<!-- /init:replace --> 本机档案不是密钥库，真实部署另按 `deployment.md` 执行并留证。
- **分支、部署与发布**：分支模型、八步工作流、发布授权、版本分支清理与系统部署边界只在 [AGENTS.md](../../AGENTS.md) ④ 维护，本指南不复制；部署操作只写 `deployment.md`，项目接入时按 AGENTS.md 的流程入口选读。

## 二、后端机制

### 1. 模块边界

- `backend/pom.xml` 是聚合父工程；`ruoyi-admin` 启动与 Web 入口、`ruoyi-framework` 安全/数据源/AOP、`ruoyi-system` 原生系统管理、`ruoyi-quartz` 定时任务、`ruoyi-common` 通用工具；业务模块独立成模块接入。
- 新业务新建 `backend/ruoyi-<模块>` 与 `com.ruoyi.<模块>`，不把业务类塞回 `ruoyi-system` / `ruoyi-admin`。启动类位于 `com.ruoyi` 根包，Spring 扫描 `com.ruoyi.**`；MyBatis 扫描 `com.ruoyi.**.mapper` 与 `classpath*:mapper/**/*Mapper.xml`。
- MyBatis 全局已开启 `mapUnderscoreToCamelCase=true`：`resultType` 指向实体时，`create_time` 等下划线列会自动映射到驼峰属性，不必再依赖手工别名；联表展示列、同名列或非实体投影仍使用显式 `resultMap`，不要假设自动映射能区分别名。新增业务同步父 POM、启动模块依赖与 `deploy/backend/Dockerfile` 的 POM/jar 复制。
- 数据库、Redis、JWT、上传/日志路径由环境变量注入，真实值不入库。

### 2. 权限与数据范围

- 功能权限双门禁：Controller 使用 `@PreAuthorize("@ss.hasPermi('业务:资源:动作')")`，前端按钮用同一权限串；菜单 SQL、后端注解、前端权限与 `doc/system-design/04-permission-matrix.csv` 对账。授权缓存登录时写入 Redis，菜单或授权变化后需刷新会话。
- 数据范围必须在 Service 每个入口显式校验：列表、详情、导出和每个动作使用同一规则；无匹配范围 fail-closed（如 SQL `1=0`），不得让空集合变成跳过过滤。范围外、不存在与无权限返回可区分的业务码。
- 管理员代办、编辑例外等逐项写进权限矩阵；不信任请求体里的状态、申请人、受理人、编号或角色。

### 3. 状态机、并发与事务

- 状态与迁移先写 `doc/system-design/03-business-flow.md`；纯规则抽 Policy 便于单测，Service 负责归属、状态与事务编排。
- 状态更新带原状态、归属或受理人条件并检查影响行数；冲突返回 409 且不写流转日志；状态更新与操作日志/时间线同事务，失败不产生部分更新。
- 新业务 Mapper 的 CAS、行锁、数据范围与并发结果必须由真实 MySQL 场景验证；Mockito 只能证明编排分支，不能证明 SQL 方言或竞态正确。

### 4. JSON、异常与业务码

- Long 主键对前端输出字符串：在 VO 中直接声明为 Java `String` 并在构造/映射转换，避免 Jackson 3 下序列化器失效导致 JavaScript 精度丢失。
- 业务模块可有独立异常与就近 handler，限定扫描包与优先级，避免被全局处理器覆盖成 500；参数校验 400、无权限/范围外 403、不存在 404、状态冲突 409、系统异常 500。错误消息可读，不向前端暴露堆栈。
- 请求 DTO 只收可写字段并做校验；更新不接收状态、归属、编号等受保护字段。前端保留业务 `Error.message` 与 `code`，对 409/404 按业务刷新或保留输入。

### 5. 分页与动态 SQL

- PageHelper 只作用于其后第一条查询：若 Service 在列表前有权限或字典查询，进入分页入口先保存分页参数并清理上下文，权限校验后再起**新页**；不要重挂旧 `Page` 或把重映射普通集合当分页结果返回。
- 列表排序入口使用 `MousseSortUtils.startPage(白名单)`：只按代码常量映射生成排序 SQL，不把请求列、表达式或方向拼进 SQL；白名单、默认方向与恶意输入忽略有单测和真库场景。
- 动态条件使用绑定参数 `#{}`；日期范围使用半开区间；表与联查列 collation 一致；明确 pageSize 默认值与上限。
- 若业务需要编号，遵循“服务端事务分配、唯一约束、显式编号不回退”；使用 Redis 计数器时明确持久化/恢复边界，避免单独回滚造成重复。用数据库序列表并发递增时，不要以 `INSERT IGNORE` 建键后再 `SELECT ... FOR UPDATE`：前者对已存在行取共享锁，多事务升级排他锁会死锁；改为 `INSERT ... ON DUPLICATE KEY UPDATE next_value = next_value` 直接取排他锁，再读取并递增，并用多线程真库测试验证编号连续无重复。

## 三、前端机制

- 路由由后端菜单驱动：`src/router/index.ts` 保留登录、注册、锁屏、401/404、个人中心、首页与原生动态页；业务页面按 `sys_menu.component` 映射到 `src/views/<模块>/<页面>/index.vue`。按钮用 `v-hasPermi`，后端仍为权限权威。
- 新业务独立放在 `frontend/src/views/<业务>/`、`api/<业务>/`、`types/api/<业务>/` 并从类型出口导出。列表使用原生 `el-table`、公共 `MoussePageHeader`、`ms-filter-form`/`ms-filter-actions`、`Pagination`、`MousseEmpty`、`DictTag`；进入页面、搜索、重置、翻页与动作成功自动刷新，失败才显示错误重试。
- 时间/日期/人员列默认 `sortable="custom"`，通过 `utils/tableSort.ts` 的 `useMousseTableSort` 与后端白名单对齐；重置筛选必须清除参数与表头箭头。人员展示统一走 `formatPersonName`/`personDisplayName`：昵称+工号无空格，缺项回退，顶栏头像旁只显示昵称。
- 皮肤单一来源 `src/config/skins.ts`：五键 default/amber/pine/rose/indigo，含主色、徽记、亮暗背景、缩略图、侧栏与窄窗渐变；装饰规则只命中 `html[data-skin]:not([data-skin='default'])`。`utils/theme.ts` 管理主题令牌，设置 store 记忆跟随系统/浅/深与皮肤。
- 加载波纹、空态组件、更新日志、页头等名称随品牌改名；首屏与指令沿用同一品牌加载图形。弹窗/抽屉复用、表单校验、防重复提交、错误保留输入、409/404 处理与减少动效是完成标准。
- 门禁：新增/重写文件零 TS error、不新增 ESLint warning；`typecheck-baseline.json` 与 `--max-warnings` 只降不升；`e2e/frontend_contract.py` 守主要设计/排序/人员口径，`vue_sfc_check.cjs` 用官方编译器查 SFC 结构。

## 四、SQL 与版本脚本

- `backend/sql/ry_20260417.sql` 为清洗后的原生基线，`quartz.sql` 为定时任务表；项目自己的业务表只通过按版本管理的幂等增量脚本维护。
- 业务脚本以项目 slug 与版本命名（例如 `mousse_vX.Y.Z.sql`），只写结构、字典、角色、菜单、授权与合成内置配置；建表用 `IF NOT EXISTS`，字典按类型+值、角色按 `role_key`、菜单在规划区间内幂等，授权按角色+菜单去重。
- 已发布脚本不原地改写；新版本新增加量并同步数据字典、Compose 只读挂载与迁移说明。禁止写 DROP/TRUNCATE 清理、真实员工/客户数据、明文口令；工号等序列由服务端与唯一约束保证。
- 静态 `sql_contract.py` 检查幂等、无示例工号/弱口令与菜单边界；首次导入、业务增量首次与重跑仍须在专用 MySQL 8 实测并写报告。

## 五、工程治理资产地图

| 资产 | 责任 |
|---|---|
| `AGENTS.md` | 唯一文档导航与协作入口：定位、文档体系、交互协议、人工复核、全面审查、系统部署、版本归档、自动发布、质量门禁 |
<!-- init:drop -->
| `.agents/skills/project-init` | 从模板派生新项目：访谈（含部署目标）、两阶段初始化、生成项目文档与待办、清理模板入口 |
| `.agents/skills/project-init` 的 `finalize_project.py` | 初始化第二阶段：全量预检、文案与文档改写、按访谈生成本机部署目标档案、移除模板工具并自删除 |
| `.agents/hooks/check_template.py` | 模板源专用自测：校验未初始化状态，并在临时副本实际跑完两阶段初始化验证生成物 |
<!-- /init:drop -->
| `.agents/skills/system-design` | 需求范围、数据字典、页面、流程、权限矩阵与实现指南 |
| `.agents/skills/local-dev-runbook` | 本地 MySQL/Redis/后端/前端/Compose 启停、验证与排障 |
| `.agents/skills/leader-code-review` | 用户明确触发的一次性评审清单，用完删除 |
| `.agents/hooks/` | 版本标注、CSV 一致性与钩子自测；纳入 CI `repo-gate` |
| `e2e/run.py` + 契约脚本 | `static` 纯源码秒级检查；`local` 真实服务场景（清单以 `--list` 为准，由项目登记） |
| `.github/workflows/ci.yml` | 后端测试/打包/覆盖率，仓库门禁，前端 lint/typecheck/build，部署配置渲染，卫生检查；项目按需补真库场景 |
| `doc/system-design/*` | 系统设计真源：数据字典、页面设计、业务流程、权限矩阵 |
| `doc/system-develop/*` | 本指南、测试策略与规则、部署、回归清单、本地重建、上线检查 |
| `doc/history-version/*` | 已归档版本的指南与报告；进行中版本放 `doc/` 根 |
| `README.md` / `CHANGELOG.md` | 新人入口与项目中文工程日志 |

重复出现的人为疏漏优先升级为静态契约或钩子；自动化规则、棘轮口径和未自动化边界维护在 `testing-strategy.md`，各版本的实测计数与证据写入测试报告；发现缺陷直接补回归测试并修复，不设独立“债务”文档。

## 六、新增业务模块接入清单

1. **先定业务语义**：在 `doc/system-design/` 写清数据字典、页面、流程与权限矩阵，在实现指南建 Task；确定模块名 `ruoyi-<业务>`、包名 `com.ruoyi.<业务>`、表前缀、菜单 ID 区段、权限标识与状态机。
2. **后端独立成模块**：新建 `backend/ruoyi-<业务>`，父 POM 登记 module 与 dependencyManagement，启动模块只加依赖；同步 Dockerfile 的 POM/jar 复制，不反向依赖启动模块。
3. **权限与数据范围**：Controller 权限注解、前端权限串、菜单 SQL 与权限矩阵一致；Service 在列表、详情、导出与每个动作显式校验，空范围 fail-closed，管理员例外逐项设计。
4. **状态与写入可靠性**：纯规则 Policy 可脱离 Spring 单测；CAS 带原状态/归属条件并检查行数，冲突 409 不写日志；状态与日志同事务；DTO 只收可写字段、VO 不直接返回实体、Long 标识输出字符串。
5. **SQL 增量**：不改已发布脚本；新版本增量建表/字典/角色/菜单/授权均幂等，在专用 MySQL 8 验证首次与重跑；角色按 role_key 授权，新菜单组件路径映射前端页面。
6. **前端复用规范**：页面、API、类型独立；列表接入公共页头/筛选/卡片表格、统一排序、人员展示、加载/空态/错误重试、防重复提交与 409/404 处理；新文件零 TS error、不新增 warning。
7. **为新业务建立测试证据**：Policy 纯单测，Service 用 Mockito 测事务/异常/权限编排；真实 SQL 条件、数据范围、排序与并发不能由 mock 冒充，在 `e2e/` 新增标准库 HTTP 场景并登记 `LOCAL_SUITE`，按项目业务补静态契约。
8. **同步文档与版本**：实现过程写实现指南，证据写测试报告；用户可见变化更新操作指南（如有）、`releaseNotes.ts`、README；接口/字段/状态/权限变化同步设计四件套、本指南与 `testing-strategy.md`。版本阶段、发布与分支清理按 [AGENTS.md](../../AGENTS.md) ④ 执行；系统部署阶段必须留下实际验证或未部署结论。
9. **部署边界随业务明确**：新增外部依赖、上传类型、定时任务、导出/异步能力时，在 `deployment.md`、目标档案与本机部署环境登记端口、卷、权限、超时、备份与恢复；真实口令/密钥/客户数据不入库，生产监控、回滚与移动端由团队按真实目标另立版本建设。
