# 项目开发指南（系统机制与要点）

> 从 `AGENTS.md` 瘦身迁出的深潜参考：模板机制、慕斯真实技术口径、若依工程要点与版本脚本规范。开发涉及状态机、数据范围、分页、权限、主题、模板初始化时按需打开对应小节，不整读。

## 目录

- [一、模板双重身份](#一模板双重身份)
- [二、后端机制](#二后端机制)
  - [1. 模块边界与原生能力](#1-模块边界与原生能力)
  - [2. 权限与数据范围](#2-权限与数据范围)
  - [3. 状态机、并发与事务](#3-状态机并发与事务)
  - [4. JSON、异常与业务码](#4-json异常与业务码)
  - [5. 分页时序与动态 SQL](#5-分页时序与动态-sql)
- [三、前端机制](#三前端机制)
- [四、SQL 与版本脚本规范](#四sql-与版本脚本规范)
- [五、工程治理资产地图](#五工程治理资产地图)
- [六、新增业务模块接入清单（从基底到自己的业务）](#六新增业务模块接入清单从基底到自己的业务)

> 文档职责与按任务选读以 [`AGENTS.md`](../../AGENTS.md) 的文档体系为准；自动化水位与验收边界见 [`testing-strategy.md`](testing-strategy.md)；部署目标、服务器访谈字段与上线步骤见 [`deployment.md`](deployment.md)。本文只讲工程机制和开发约定。

## 一、模板双重身份

慕斯不是一次性业务系统，也不是空占位符脚手架：默认分支内容可直接启动体验示例工单，同时保留模板初始化能力。

- **模板源状态**由 `.template-version`（当前 `0.2.0`）、`.template-manifest.json`、README 的领域模板说明、`project-init` 技能和 `check_template.py` 共同标识。慕斯自身以 `admin-penal` 为集成分支，从它拉 `feature/vX.Y.Z` / `fix/vX.Y.Z` 并合回；派生项目以 `main` 为集成分支。LICENSE 默认署名为模板作者 SpeakingBottle。
- **新项目初始化（两阶段）**：复制或派生仓库后使用 `.agents/skills/project-init`。`init_project.py --apply` 机械替换品牌（中文名、英文帕斯卡名、大写常量、slug）、版权与年份，对含 `Mousse`/`mousse` 的组件目录、加载指令、登录背景、SQL 文件与文本引用同步改名（含保留的技能/钩子说明，工具自身与待删模板自测除外），重置 `CHANGELOG.md`，移除 `.template-version` 与模板清单，并写入一次性 `.init-state.json`。`finalize_project.py --summary --tagline --release-date --apply` 读取身份，先完整预检（不写入）再生成项目专属 README、AGENTS、releaseNotes、Issue/PR 模板、实现指南与测试报告骨架，改写登录/首页/package 文案，移示例原始设计到 `doc/examples/demo-ticket/` 并建立正式设计待办，清理 `project-init`、`check_template.py`、模板 Issue 外链配置与 CI 模板任务；写入前残留扫描不通过则不落盘。两阶段都拒绝覆盖已初始化/已收尾项目。
- **自动化边界**：定位由访谈给出的 `--summary/--tagline` 驱动，生成的是诚实标注“初始化阶段/待实测/待确认”的项目初稿，不编造需求；原创 Logo/背景/加载与空态美术、真实设计四件套、部署验收仍由团队负责并在 README「初始化待办」登记。初始化时示例 SQL 同步改名为 `<slug>_v<模板版本>.sql`，慕斯源内已发布的 `mousse_v0.1.0.sql` 不改名。部署访谈只采集是否有可用服务器与非敏感环境信息：已有服务器时生成仅本机、已忽略的 `deploy/target.local.env`，口令/私钥不入库，字段与用途见 [`deployment.md`](deployment.md)。机械改名与文档生成不等于原创品牌设计。收尾阶段 `sanitize_baseline_sql` 还会过滤生成的 `backend/sql/ry_20260417.sql`：仅保留超级管理员用户 `B0001`、`admin` 角色、根部门及管理员绑定，删除普通/示例角色、示例用户、额外部门与其授权，并将默认工号序列归位到 `B0002`；不连接已有数据库，已使用模板旧库需另行迁移。
- **内部技术命名不随品牌强制改**：`--ms-` 令牌、`ms-` 类前缀、`com.ruoyi` 基础包、Maven 子模块名 `ruoyi-*` 是模板技术标识。新项目可沿用，不与默认文案混淆。
- **模板自测**：`python .agents/hooks/check_template.py .` 校验源状态与模板资产，并在临时副本实际跑完 init → finalize；断言预检不写入、生成的项目文档/界面文案/待办骨架/参考归档正确、入口与 CI 模板任务清零、旧品牌与模板机制残留为零、钩子与静态契约通过、重复执行被拒绝。追加 `--with-build` 时还会对收尾后的新项目真实执行 `mvn -B -ntp package`、`npm ci`、`npm run lint`、`npm run typecheck`、`npm run build:prod`，CI `template-selftest` 始终启用；`repo-gate` 与 `template-selftest` 都依赖受跟踪的 `.agents/`，不要忽略整个目录。

## 二、后端机制

### 1. 模块边界与原生能力

- `backend/pom.xml` 是 Maven 聚合父工程；`ruoyi-admin` 启动与 Web 入口、`ruoyi-framework` 安全/数据源/AOP、`ruoyi-system` 原生系统管理、`ruoyi-quartz` 定时任务、`ruoyi-common` 通用工具，`ruoyi-demo` 是独立示例业务。
- 新业务新建 `backend/ruoyi-<模块>` 与 `com.ruoyi.<模块>`，只依赖基础模块，不反向依赖启动模块，不把业务类塞回 `ruoyi-system`。启动类位于 `com.ruoyi` 根包，Spring 扫描 `com.ruoyi.**`；MyBatis 扫 `com.ruoyi.**.mapper` 与 `classpath*:mapper/**/*Mapper.xml`，示例 XML 在 `backend/ruoyi-demo/src/main/resources/mapper/demo/`。
- 原生能力保持通用：工号与密码登录、注册开关、验证码、用户/角色/菜单/部门/岗位/字典/参数/公告公告已读、操作与登录日志、在线用户、定时任务、缓存/服务监控。上传不再写业务归属；操作日志只使用原生业务类型；无第三方登录和工作台回调。
- `backend/ruoyi-admin/src/main/resources/application*.yml` 的库名、路径、JWT 等由环境变量占位，真实值不落仓库。测试 profile 只服务自动化，不复制为生产配置。

### 2. 权限与数据范围

- **功能权限双门禁**：Controller 写 `@PreAuthorize("@ss.hasPermi('demo:ticket:list')")`，前端按钮用同一权限串 `v-hasPermi`，菜单 `sys_menu.perms` 与 `doc/system-design/04-permission-matrix.csv` 四方核对。权限缓存登录时写入 Redis，菜单或授权 SQL 变更后已登录用户需重新登录。
- **数据范围在 Service，且每个入口都校验**：`DemoTicketServiceImpl.currentUser()` 从 `SecurityUtils` 取登录用户与角色键；管理员为 `user_id=1` 或角色含 `admin`。`DemoTicketPolicy` 纯静态给出 `ALL` / `HANDLER` / `REQUESTER` / `NONE`。
  - `admin`、`demo_manager` 全部可见，但仍受动作规则约束，管理员不默认放宽编辑。
  - `demo_handler` 可见 `status='pending' OR handler_id=当前用户`；`demo_requester` 只见 `applicant_id=当前用户`；无匹配范围返回 `NONE`，SQL 使用 `1=0` fail-closed，绝不把空集合拼成跳过过滤。
  - 列表与详情共用同一 `dataScope` SQL 片段；动作先查详情做范围校验，再校验状态与归属。范围外与不存在分别返回 403、404；无角色/空部门等无范围工号得到空列表。
- **动作规则**：编辑仅申请人本人且状态 `pending`（管理员也不放宽）；取消申请人本人或管理员且 `pending`；受理、驳回需相应权限且 `pending`；完成需 `processing` 且是受理人本人或管理员代办。状态与归属以数据库为准，不信任请求体里的状态、申请人、受理人或编号。
- 权限标识固定 8 个：`demo:ticket:list`、`query`、`add`、`edit`、`cancel`、`accept`、`reject`、`complete`；对应菜单 2000–2008，角色只按 `role_key` 授权，仅三个 `demo_*` 角色获得示例权限；基线已删除 `common` 普通角色。

### 3. 状态机、并发与事务

- 状态值：`pending` 待受理 → `processing` 处理中 → `completed` 已完成；分支 `pending` → `rejected` 已驳回或 `cancelled` 已取消。`completed/rejected/cancelled` 为终态，不允许再变更状态或编辑；非法字典值在入口拒绝，不做隐式修正。
- **CAS 条件更新**：`DemoTicketMapper.updateDemoTicketStatus` 的 `WHERE` 同时带原状态 `from_status` 及归属/受理人条件；受理时写 `handler_id` 且要求原 `handler_id IS NULL`；非管理员取消带 `applicant_id`；非管理员完成带 `expectedHandlerId`；管理员代办不改变受理人。Service 检查影响行数必须为 1，否则抛冲突 409。
- **同一事务写日志**：`@Transactional(rollbackFor = Exception.class)` 包住状态更新与 `demo_ticket_log` 流水；冲突或校验失败不写日志、不产生部分更新。编辑不写状态日志；提交、受理、驳回、取消、完成各写一条，备注 trim 后落库，时间线按 `id` 升序。
- 业务规则集中在 `DemoTicketPolicy` 与 Service，可脱离 Spring 做单测；SQL 的 CAS 与范围仍需真库验证，单测 mock 不能代替数据库并发行为。重复点击、两个处理人同时受理同一单只能一人成功，败者收到 409/403 后刷新列表与详情。

### 4. JSON、异常与业务码

- **Long 主键对前端一律字符串**。Jackson 3 环境下旧的 Jackson 2 `@JsonSerialize(using = ToStringSerializer.class)` 未对 `Long` 生效，因此 VO 标识字段直接声明为 Java `String`，在构造/映射处 `String.valueOf`；实体内部仍保留 `Long`。新增 VO 后必须用真实 HTTP 响应确认 `ticketId`、日志 ID 等是字符串而不是数字。
- 示例模块自有 `DemoTicketException(code, message)` 与 `DemoTicketExceptionHandler`。处理器必须带 `@Order(Ordered.HIGHEST_PRECEDENCE)` 且限定 `basePackages = "com.ruoyi.demo"`，否则会被若依全局处理器覆盖成 500。映射：参数校验 400、数据范围/归属/无权限 403、不存在 404、状态冲突 409、编号溢出等系统异常 500，未知异常继续交给全局处理，不把堆栈返回前端。
- 请求 DTO 只收可写字段并做 `@NotBlank/@Size/@Min/@Max/@PastOrPresent` 等校验；更新不接收 `ticketType`、状态、受理人、编号；`description` 允许换行并做 trim。非法 JSON/类型不匹配也归 400。
- 前端 `utils/request.ts` 保留业务 `Error.message` 与 `code`；对话框对 409 提示并刷新列表/详情、关闭动作框；404 刷新；校验或其它错误内联显示且保留用户输入。

### 5. 分页时序与动态 SQL

- **PageHelper 只作用于其后第一条查询**。若 Service 在列表查询前先校验或查询权限，分页会被前置查询吃掉，表现为每页返回全部行、total 等于本页条数。修法：进入分页入口先留存分页参数并 `PageHelper.clearPage()`，等校验收口，查询列表前用 `startPage` 重起一个**新页**；不要把旧 `Page` 重挂回去，也不要将重映射后的普通集合直接当分页结果返回而丢 total。慕斯列表入口统一用 `MousseSortUtils.startPage(白名单)` 进入分页；有前置查询或需要回收分页上下文的入口配合 `try/finally clearPage()`，Service 先完成参数归一化再查列表。
- **列表排序白名单与拼音**：`MousseSortUtils.startPage(Map<String,String>)` 从 `TableSupport` 取 `orderByColumn/isAsc`，只按代码常量白名单解析为 `列名 asc|desc` 后用 `setUnsafeOrderBy` 交给 PageHelper；请求列不在白名单时返回默认顺序，方向只认 `desc/descending`，其余按升序，绝不把请求值直接拼进 SQL。人员姓名用 `MousseSortUtils.pinyin(expression)`（MySQL `COLLATE utf8mb4_zh_0900_as_cs`），派生展示名、日志登录工号同样适用。Redis 在线会话不分页，`SysUserOnlineController` 对 `displayName/loginTime` 在内存排序，其中姓名用 `Collator.getInstance(Locale.CHINA)`；部门树由 Controller 对平铺结果按 `createTime` 稳定排序后交前端建树；角色授权弹窗等在本地全集排序再分页。新增时间/日期/人员列必须同时登记后端白名单、前端列 `prop`、单测与静态契约。
- 演示列表 Mapper：动态条件用绑定参数 `#{}` 防注入；标题/编号模糊查询；类型/优先级/状态等值；日期半开区间 `create_time >= beginDate` 且 `< date_add(endDate, interval 1 day)`；`pageSize` 默认 10、上限 100；`beginDate > endDate` 参数错误 400。列表只回展示 VO，不下发 `description` 全文，详情按权限单独取。
- Mapper XML 的 `#{name}`、`${name}` 与 `<foreach collection>` 名称必须与方法参数 `@Param` 或合法 POJO 属性对应；改映射先看接口与测试。数据库显式 `utf8mb4`，新表排序规则与联查列的 collation 保持一致，避免跨表 `Illegal mix of collations`。
- 编号由 Redis `opsForValue().increment` 按日生成，首次设置 48 小时过期；超过 9999 返回 500；插入遇唯一键冲突只重取号重试一次且不重复续期 TTL；编号服务端生成，编辑不可改类型与编号。

## 三、前端机制

- 路由由后端菜单驱动：`src/router/index.ts` 只保留登录、注册、锁屏、401/404、个人中心、首页与原生动态页；业务页面经 `sys_menu.component` 映射到 `src/views/<模块>/<页面>/index.vue`，静态路由不写死示例工单。按钮权限用 `v-hasPermi`，菜单可见性与接口授权仍以后端为准。
- 列表页参考 `views/demo/ticket/index.vue`：`MoussePageHeader` 说明并把页面级主操作（如带权限的新建）放进 `#actions` 右上角；筛选带用 `ms-filter-form`，动作区 `ms-filter-actions`；列表直接使用原生 `el-table` 与 `Pagination`，不另写工具栏、刷新列表、列设置或私有表格外观，而由 `assets/styles/ms.scss` 公共层统一承载卡片面、吸顶表头、状态 `DictTag` 与 `ms-operation-btn`；请求失败才显示错误重试条，超过三项动作收进"更多"菜单；空数据用 `MousseEmpty`，加载完成后才渲染，有筛选时在空态区给"重置筛选"入口。进入页面、搜索、重置、翻页与动作成功会自动重取列表。列表的时间、日期与人员列写 `sortable="custom"`，`<el-table>` 绑定 `ref="tableRef"` 与 `@sort-change="handleSortChange"`，通过 `utils/tableSort.ts` 的 `useMousseTableSort(params, reload)` 写回 `orderByColumn/isAsc` 并重载；`resetSort()` 清除查询参数、本地排序与表头箭头，重置筛选必须调用。打开编辑时若行数据不含正文，先调详情取全量，不猜测缺失字段。
- 弹窗与抽屉：`TicketFormDialog` 新建/编辑复用，编辑时编号与类型只读并提示不可改；过去日期禁用但保留未改的历史期望日期；提交手动校验并用 loading 防重。`TicketDetailDrawer` 窄屏 100% 宽，展示基本信息、正文与时间线并暴露 `reload`。`TicketActionDialog` 对备注 trim 与长度校验，失败保留输入；按钮显示条件与 Policy 一致但不替代后端校验。
- **皮肤与明暗单一来源**：`src/config/skins.ts` 定义五键 `default/amber/pine/rose/indigo`，含主色、徽记、亮/暗背景、缩略图、玻璃侧栏与窄屏渐变。`utils/theme.ts` 的 `handleThemeStyle` 由主色算亮暗色阶与文本/填充令牌；`store/modules/settings.ts` 管理跟随系统/浅/深三态与皮肤持久化，皮肤优先于自动底色。风格规则只写 `html[data-skin]:not([data-skin='default'])`，经典保留原生外观。
- **原创品牌资产与默认头像**：`src/assets/logo/{logo,amber,pine,rose,indigo}.svg`、`public/favicon.svg`、`src/assets/images/skins/*-{light,dark}.svg`、`login-mousse.svg` 均手写矢量、亮暗成对、无外链；装饰背景只用低对比柔光抽象母题与大面积留白（琥珀/绯霞丝缎褶皱、青岚柔焦色场与极淡轮廓、靛蓝斜向冷光束），默认登录底为中性雾光，不画具象物件；功能图标仍在 `src/assets/icons/svg` 沿用原生通用图标并供菜单图标选择器运行时调用。唯一内置位图头像是用户提供的 `src/assets/images/profile.jpg`（512×512 晚霞山居、无 EXIF/GPS）；`store/modules/user.ts`、锁屏与用户详情均以它作为头像为空或加载失败时的缺省值，不上传覆盖个人头像。`MousseEmpty` 为中性叠放表格卡片空态，全站页面空态统一复用它（仅封装内部出现 `el-empty`）；`MousseChangelog` 在版权区弹出用户更新说明，`MoussePageHeader` 读取路由标题与说明。
- **人员展示统一口径**：前端 `utils/person.ts` 的 `formatPersonName(nickName,employeeId,fallback)` 与 `personDisplayName(person,fallback)` 是昵称+工号的唯一入口；后端 `PersonNameUtils.display` 与 SQL 派生表达式同语义，trim 后直接拼接、无空格，缺一项回退另一项，相等不重复，双空返回空串由页面显示占位。引用型人员字段（申请人、受理人、创建者、更新者、操作人员、登录人员、时间线操作者等）由后端返回合并展示名，前端不拿展示名回写登录凭据；需要同时维护两项资料的主数据表保留独立「工号」「昵称」列。登录、注册、个人中心、用户选择器、角色成员与读者明细的字段、提示和校验统一使用“工号”。数据库工号列与接口/实体属性统一命名 `employee_id` / `employeeId`：`sys_user.employee_id` 为字符串登录工号，`user_id` 为自增数字主键；`sys_logininfor.employee_id` 记录登录工号；`SysUserOnline.employeeId` 随会话返回。MyBatis resultMap、动态条件占位符、Controller 查询对象与前端类型/表单必须同步，旧 `user_name/userName` 不再作为接口字段。Spring Security 的标准 `getUsername()` 与登录请求 DTO 的 `username` 名称保留，其值取员工工号。
- **默认工号生成**：`EmployeeIdUtils.format/parseSequence` 维护 `B0001` 起至少四位、超 9999 自然扩展的格式与解析；`SysUserServiceImpl.insertUser` 在 `@Transactional` 事务中调用 `SysUserMapper` 的序列表行锁：`selectEmployeeIdNextValue`（`FOR UPDATE`）→`incrementEmployeeIdSequence`→查重并返回下一个 `Bnnnn`，随后插入用户、岗位与角色关联；失败回滚连同序号。显式 `Bnnnn` 工号调用 `raiseEmployeeIdSequence` 将下一序号推进到其后，非 B 格式视为自定义不推进；`uk_employee_id` 唯一约束禁止复用工号（含已逻辑删除）。新增接口允许 `employeeId` 为空由服务端生成，修改接口拒绝清空。并发验证不能只靠单线程 UI 实测，应观察数据库序列行锁与唯一约束；`EmployeeIdUtilsTest` 覆盖格式边界与解析。
- **用户管理科室口径**：沿用原生 `sys_dept` 树与 `sys_user.dept_id`，不新增字段。`SysUserMapper.xml#selectUserList` 在 `deptId` 之后、`${params.dataScope}` 之前增加 `params.roleKeys` 角色过滤：以 `EXISTS` 关联 `sys_user_role → sys_role`，只认 `del_flag='0' AND status='0'` 且 `find_in_set(role_key, …)` 的角色，避免一人多角色被放大成重复行，也不绕过数据范围。前端 `buildListParams()` 同时服务列表与导出；`getDeptTree()` 把根部门子节点提升为可选项（只有根时兜底），`getUser()` 返回的非管理员角色用于角色下拉，停用项禁用。列表与详情展示的部门/科室是派生标签，不改变“归属部门”保存的直接节点语义。原生用户页新增查询字段后须通过类型棘轮（选项过滤为具备非空 `roleKey/roleName` 的收窄类型）。
- **加载与动效**：`config/loading.ts` 定义 `MOUSSE_LOADING_SVG/VIEW_BOX`；`directive/mousseLoading.ts` 必须在 Element Plus 注册后覆盖 `v-loading`，并供 `plugins/download.ts`、`plugins/modal.ts`、登录按钮使用；首屏 `index.html` 预挂载同源 SVG。`assets/styles/loading.scss` 旋转/呼吸动画在 `prefers-reduced-motion` 下退化为静态或轻微呼吸；主题切换圆形 View Transition 同样尊重减少动效。
- **通用组件**：`components/UserSelect.vue` 由宿主 `fetchUsers` 注入候选、`seed` 回显，不内置业务角色过滤；`ExcelImportDialog` 只负责通用上传/模板/更新选项；`Breadcrumb`、`Pagination`、`DictTag`、`RightToolbar` 等原生通用组件保持中性。原生页面不得再向已移除的业务页头插槽 teleport。
- 门禁口径：新增/重写文件零 TS error；`typecheck-baseline.json` 与 ESLint `--max-warnings` 只降不升；`e2e/frontend_contract.py` 守皮肤键、令牌前缀、用户可见文案与挂载点；`node e2e/vue_sfc_check.cjs` 借前端本地 Vue 编译器检查模板闭合、裸 `<template>` 与注释配对。

## 四、SQL 与版本脚本规范

- `backend/sql/ry_20260417.sql` 是若依原生基线，`quartz.sql` 是 Quartz 原生表，`mousse_v0.1.0.sql` 是示例模块幂等增量。初始化项目后增量文件名随 slug 改为 `<slug>_v0.1.0.sql`，Compose 挂载与 README 引用一起更新。
- 基线只包含原生 `admin` 角色、原生菜单（admin 由框架通配放行）及工号序列表 `sys_employee_sequence`，不再包含 `common` 普通角色或其菜单授权，也不含演示人员、部门树、岗位业务数据、公告或客户数据。示例增量幂等预置内置人员 B0002–B0004 并绑定三个演示角色，写入的仅是合成资料与基线公开占位散列。通知已读表 `sys_notice_read` 以 `(notice_id, user_id)` 唯一，重复已读幂等。
- 版本增量只写结构、字典、角色、菜单与授权等内置配置。建表 `IF NOT EXISTS`，字典按 `dict_type + dict_value` 判存在，角色按 `role_key`，菜单固定区间 2000–2008 且 `INSERT ... ON DUPLICATE KEY UPDATE` 保持可重跑；授权按 `role_key + menu_id` 联表且 `NOT EXISTS` 去重。禁止对 `sys_user`、`sys_user_role`、`sys_dept`、`sys_post` 写入示例数据，禁止明文/bcrypt 口令，禁止 `DROP/TRUNCATE` 清理脚本。
- 已发布版本脚本不原地改写；新版本新增 `backend/sql/<slug>_vX.Y.Z.sql` 并同步部署挂载（`deploy/docker-compose.yml` 的 init 挂载为只读）与数据字典。菜单新号段先规划再写，不占用测试随机 ID 抬高自增。
- 重跑验证：同一干净库顺序执行三份脚本应成功；再执行增量一次应无重复行、无错误。静态守门由 `e2e/sql_contract.py` 检查幂等关键字、无示例工号/弱口令写入、菜单权限数量与文档一致；真库实跑仍是冻结验收必做项。

## 五、工程治理资产地图

| 资产 | 责任 |
|---|---|
| `AGENTS.md` | 入口：定位、文档体系、交互协议、工作流、DoD、红线 |
| `.agents/skills/project-init` | 从领域模板派生新项目：访谈（含部署目标）、机械换品牌、按定位生成文档与待办、归档参考、清理模板入口、验证；`assets/` 为项目化文档模板 |
| `.agents/skills/project-init` 的 `finalize_project.py` | 初始化第二阶段：全量预检 → 文案/文档生成与改写（含按访谈生成本机部署目标档案）→ 移除模板工具并自删除 |
| `.agents/skills/system-design` | 慕斯/新项目需求设计四件套与实现指南 |
| `.agents/skills/local-dev-runbook` | 本地 MySQL/Redis/后端/前端/Compose 启停、验证与排障 |
| `.agents/skills/leader-code-review` | 用户明确触发的一次性评审清单，用完删除 |
| `.agents/hooks/` | 版本标注、CSV、模板初始化自测与各自测试；纳入 CI `repo-gate`、`template-selftest` |
| `e2e/run.py` + 契约脚本 | `static` 纯源码秒级检查；`local` 真实服务场景；`--list` 可查看清单 |
| `.github/workflows/ci.yml` | 后端测试/打包/覆盖率汇总，仓库门禁，模板自测与生成物真实构建，前端 lint/typecheck/build，一次性 MySQL/Redis 的真库 HTTP 回归（`local-e2e`），发布标签校验，卫生检查 |
| `doc/system-develop/*` | 本指南、测试策略与自动化水位、部署、回归清单、本地重建、上线检查 |
| `doc/history-version/*` | 已归档版本的指南与报告；进行中版本放 `doc/` 根 |
| `README.md` / `CHANGELOG.md` | 新人入口与快速开始、中文工程日志 |

重复出现的人为疏漏优先升级为静态契约或钩子；当前测试水位、棘轮和浏览器/容器未自动化边界只维护在 [`testing-strategy.md`](testing-strategy.md)，门禁基线只许收紧；发现缺陷直接补测试并修复，不建独立债务文件。


## 六、新增业务模块接入清单（从基底到自己的业务）

> 基底的价值是让团队稳定接入自己的业务，不是把示例堆成复杂产品。示例工单只示范一条最小完整路径；真实项目按本节新增独立模块，不把业务写进 `ruoyi-system`、`ruoyi-admin` 或示例目录，也不以扩展示例的复杂度作为模板验收方式。

1. **先定业务语义再写代码**：在 `doc/system-design/` 写清数据字典、页面设计、业务流程与权限矩阵，在实现指南建 Task；确定独立模块名 `ruoyi-<业务>`、基础包 `com.ruoyi.<业务>`、表前缀、菜单 ID 区段、角色/权限标识与状态机。新项目先完成自身定位与品牌资产，再立首个业务 Task。
2. **后端独立成模块**：新建 `backend/ruoyi-<业务>` 并在父 POM 登记 `<module>` 与 `dependencyManagement`，启动模块只加依赖；新业务不反向依赖 `ruoyi-admin`，只依赖所需基础模块。同步 `deploy/backend/Dockerfile` 的 POM/jar 复制；初始化收尾已自动清理示例模块及其全部 POM 引用，新增模块照此接入而不恢复示例。
3. **权限与数据范围双门禁**：Controller 写 `@PreAuthorize("@ss.hasPermi('业务:资源:动作')")`，前端按钮用同一权限串；数据范围在 Service 每个入口显式校验，SQL 显式 `ALL/HANDLER/REQUESTER/NONE` 等策略并用 `1=0` fail-closed。列表、详情、导出与每个动作使用同一规则，管理员例外必须逐项设计并写进权限矩阵。
4. **状态与写入可靠性**：纯规则先抽 Policy 便于单测；状态更新带原状态/归属/受理人条件并检查影响行数，冲突返回 409 且不写日志；状态变更与日志、操作历史同事务；重复提交、幂等与并发竞态写进设计并在真实服务验证。请求 DTO 只收可写字段，VO 不暴露实体，Long 标识按项目口径输出字符串。
5. **SQL 增量与菜单授权**：不改已发布脚本；新版本增量建表、字典、角色、菜单、授权均幂等并在专用 MySQL 8 验证首次与重跑。新增 `业务` 菜单组件路径映射到前端 `views/<业务>/...`，角色按 `role_key` 授权，新权限同步 `permission_contract.py`、权限矩阵与回归清单。数据库、Redis 或编号服务丢失后的恢复边界需在设计时明确。
6. **前端复用基底规范**：页面放 `frontend/src/views/<业务>/`，API 与类型独立归档并由 `types/api/index.ts` 导出；列表用 `MoussePageHeader` 的 `#actions` 放页面级主动作、`ms-filter-form`/`ms-filter-actions` 做筛选带、直接使用原生 `el-table` 与公共 `ms.scss` 卡片表格；时间/日期/人员列按默认规则接入 `useMousseTableSort` 与后端白名单，人员统一走 `formatPersonName`。加载、空态、错误重试、防重复提交、409/404 处理与既有规范一致，新文件零 TS error、零新增 lint warning。
7. **为新业务建立测试证据**：Policy 写纯 JUnit 单测，Service 写 Mockito 事务/异常/权限编排测试；真实 SQL 条件、数据范围、排序与并发不能由 mock 冒充，在 `e2e/` 新增标准库 HTTP 场景并登记 `e2e/run.py` 的 `LOCAL_SUITE`，在 `ci.yml` 的 `local-e2e` 配好自己业务所需测试账号、种子或开关（仅一次性专用实例）。前端静态契约按新权限、字段、组件挂载点补充 `frontend_contract.py` 等脚本；新增业务约定先升级为脚本再靠评审记忆。
8. **同步文档与版本资产**：实现过程写实现指南，测试证据写测试报告；影响用户的功能同步操作指南、`releaseNotes.ts` 与 `README.md`；接口/字段/状态/权限变化同步设计四件套、本指南与 [`testing-strategy.md`](testing-strategy.md) 的测试水位/边界。每版结束按 `AGENTS.md` 的固定顺序推进：人工复核 → 全面审查 → 系统部署 → 版本归档 → 自动发布并合回 `main`，不把自动测试通过当成用户验收，也不把系统部署和版本发布混为一谈。
9. **部署边界随业务明确**：新增外部依赖、上传类型、定时任务、导出/导入或后台异步能力时，在部署文档与上线检查登记端口、卷、权限与超时；真实口令、密钥与客户数据不入库。仓库只提供最小通用 Compose，项目自己的生产级监控、备份、回滚、移动端等由团队按实际目标环境另立版本建设。
