# 变更日志

本文件记录慕斯模板自身的工程变更，使用中文标题与中文说明；面向使用者的版本说明在 `frontend/src/config/releaseNotes.ts`。由 `project-init` 派生的新项目会重置本文件并从自己的 `[未发布]` 开始，只保留模板溯源。

## [未发布]

### 示例人员更名、初始化基线清理与侧栏顶部细线修复（Task38，2026-12-26，进行中）

- **示例人员更名**：示例增量内置人员改为常见占位昵称——`B0002` 张三（示例申请人/demo_requester）、`B0003` 李四（示例处理人/demo_handler）、`B0004` 王五（示例主管/demo_manager），邮箱占位同步为 `zhangsan/lisi/wangwu@mousse.local`；角色名、工号、权限与初始口令不变。`B0001` 慕斯仍为超级管理员；新增人员默认工号仍从 `B0005` 起。同步本地复核库、SQL 契约、AGENTS/README、设计与开发文档、操作指南、更新说明。
- **项目初始化清理**：`finalize_project.py` 新增 `sanitize_baseline_sql/sanitize_baseline_seed`，在生成项目的 `backend/sql/ry_20260417.sql` 中只保留超级管理员 `B0001`（昵称随新品牌）、`admin` 角色、根部门（随新品牌命名的“科技”根节点）及管理员角色绑定；删除其余示例用户、普通/示例角色、示例部门和非管理员绑定/授权，并把 `sys_employee_sequence` 归位到 `next_value=2`（新项目首个自动工号为 `B0002`）。示例增量 SQL 与模块继续整体删除。`check_template.py` 在临时副本注入额外示例用户/角色/部门及授权后运行收尾，确认全部被清除，自测由 140 项增至 **147 项通过**；该清理只作用于生成脚本，不连接或改写已有数据库。
- **侧栏顶部浅线**：截图中的细线来自 `skin.scss` 装饰皮肤 `#app .sidebar-container` 的 `box-shadow: inset 0 1px 0 rgba(255,255,255,.1)`，它沿固定侧栏最上沿画了一条 1px 高光。移除该顶部 inset，只保留右侧细分隔与外侧柔和投影；未改背景美术、布局或其他皮肤。`frontend_contract.py` 增加静态回归，禁止重建装饰侧栏顶部 inset 高光。
- **验证摘要**：最终前端 typecheck 169/169、lint 0 error/247 warning（上限 252）、生产构建通过（295 个产物文件）；静态契约 5/5、模板自测 147、CSV 与版本标注钩子通过。隔离新库验证 4 名内置人员为慕斯/张三/李四/王五、对应四角色、仅 1 根部门、下一工号 5。Chromium 管理员登录用户列表显示 B0002 张三、B0003 李四、B0004 王五；开启青岚后计算样式侧栏 `box-shadow` 仅右侧 inset 与外投影，无顶部高光，截图无可辨顶部浅线。仅本地提交 `e3cc7ac`，未 push/tag/Release，人工复核仍待确认。

### 默认工号、角色精简与内置示例人员（Task36，2026-12-26，进行中）

- **工号默认规则**：内置管理员改为 `B0001`，种子作者/更新者同步为 `B0001`。新增用户不填工号时，由后端 `SysUserServiceImpl.insertUser` 在新增事务内锁定 `sys_employee_sequence` 行，按 `B0001`、`B0002`……四位起顺序分配，超过 9999 自然扩展；内置人员占用至 `B0004`，后续首个默认值为 `B0005`。`EmployeeIdUtils` 负责格式与解析，显式 `Bnnnn` 工号会把序列推进到其后；`sys_user.employee_id` 增加唯一约束 `uk_employee_id`，逻辑删除的工号不复用，修改用户不可清空工号。前端新增用户时工号不再必填，输入框提示留空自动生成；修复新增接口残留 `@NotBlank` 校验导致自动分配被拦截的问题。
- **删除普通角色**：从基线和本地复核库删除 `common`（普通角色）定义、全部菜单授权及测试夹具的角色绑定；后端只保留内置 `admin` 与示例 `demo_manager/demo_handler/demo_requester`。权限矩阵移除普通角色列，权限契约要求矩阵恰好为 admin + 三个示例角色；单测中的未配置角色改用中性名称，不再依赖 `common`。
- **内置人员覆盖全部角色**：示例增量幂等预置 `B0002` 示例申请人（`demo_requester`）、`B0003` 示例处理人（`demo_handler`）、`B0004` 示例主管（`demo_manager`），按工号判重、按 `role_key` 绑定；连同 `B0001` 慕斯（admin）共四名合成内置人员。初始口令散列仅复用基线已有公开占位值，不写口令明文、真实资料或演示工单；新项目收尾移除示例模块时一并移除三个示例人员，仅保留 `B0001`，默认工号从 `B0002` 开始。`sql_contract.py` 白名单校验内置人员、角色绑定、序列推进与无普通角色；`frontend_contract.py` 增加格式、事务分配与表单留空断言；新增 `EmployeeIdUtilsTest` 3 项，后端单测共 34 项。
- **验证摘要**：最终后端 34 单测/打包通过并重启；隔离临时库顺序初始化并重跑示例增量无重复，32 张表、4 名内置人员/角色对应、序列 next=5；真实 HTTP 用四名内置人员完成登录、申请人提交/编辑/取消、处理人受理/完成、主管驳回、越权 403、管理员/主管范围；连续新增不填工号得到 `B0005`、`B0006`，清空已有工号被拒；Chromium 以 `B0002` 复验仅见本人示例菜单和三张实测工单，管理员新增弹窗显示自动生成提示。实测产生的临时用户/工单/日志/会话已清理，本地序列恢复为下一号 `B0005`。前端 lint 0 error/247 warning（上限 252）、typecheck 169/169、构建通过，静态契约 5/5、模板自测 140、文档钩子通过。仅本地提交 `b855945`，未 push/tag/Release，人工复核仍待确认。

### 顶栏头像昵称例外（Task34，2026-12-26，进行中）

- 顶部导航栏头像旁只显示当前昵称（管理员为「慕斯」），不再拼接或显示工号；昵称去首尾空白后为空时显示「—」。首页问候、锁屏、工单与日志等引用型人员展示继续使用「昵称+工号」，不改接口与数据。
- 同步 `AGENTS.md`、初始化 AGENTS 模板、页面/业务流程设计、回归清单、操作指南与用户更新说明；`frontend_contract.py` 守护顶栏仅绑定 `userStore.nickName` 且不得出现 `formatPersonName/userStore.name`，同时确认首页问候与锁屏仍为合并名。
- 最终前端 typecheck 169/169、lint 0 error/247 warning、生产构建通过；静态契约 5/5、模板自测 140 项、文档钩子通过。Chromium 以管理员登录：顶栏头像区文本为「慕斯」，首页问候仍为「上午好，慕斯admin」。仅本地提交 `109e6b5`，未 push/tag/Release，人工复核仍待确认。

### 第三轮人工复核修订（Task27–32，2026-12-26，进行中）

- **治理与初始化（Task27、Task31）**：删除模板仓库的 `CONTRIBUTING.md` 与生成模板、CI、文档中的对应要求；主分支 Cocoa 也完成同一清理（仅本地提交 `38aefcf`，未推送）。新项目收尾时系统更新日志只保留一条新的初始化说明，清除模板历史、旧皮肤名称与模板入口。
- **皮肤命名与阴影（Task28）**：五套皮肤统一为通用名称/键「经典(default)、琥珀(amber)、青岚(pine)、绯霞(rose)、靛蓝(indigo)」，同步徽记、背景资产路径、显示名、用户说明和指南；按用户撤回背景改稿，最终背景保留既有柔光美术，不保留试画的几何纹样。修复装饰皮肤下首页卡片发灰发重的投影：浅色改为按当前主色轻染色的短位移低透明阴影，深色使用低透明黑色短阴影。
- **工号与人员展示（Task29、Task31、Task32）**：登录凭据字段统一称「工号」，引用型人员展示统一为无空格的「昵称+工号」（如「慕斯admin」「陈博文admin」），SQL 派生、后端 `PersonNameUtils` 与前端 `formatPersonName/personDisplayName` 同口径；用户主数据、角色成员、公告读者等保留独立的「工号」「昵称」列。内置管理员工号由模板标识 `mousse` 改为通用 `admin`，昵称由「慕斯管理员」改为「慕斯」，种子创建者/更新者同步 `admin`，新项目初始化沿用管理员工号 `admin`、昵称随项目中文名。最终将持久化列 `sys_user.user_name`、`sys_logininfor.user_name` 统一改名为 `employee_id`，Java/JSON/前端属性改为 `employeeId`，Mapper 联表、登录会话、筛选、排序、导入导出与校验同步；`user_id` 仍是自增主键，`create_by/update_by/oper_name` 等审计值仍保存工号字符串。本地复核库原地改名保留数据，新建库由基线直接生成新列。
- **全站时间/人员列排序（Task30、Task31）**：用户、角色及成员、部门树、岗位、字典、参数、公告及已读人员、操作/登录日志、在线用户、定时任务日志、示例工单及角色授权弹窗的时间/日期/人员列接入升降序与重置清箭头；后端 `MousseSortUtils.startPage(白名单)` 仅接受常量列映射，人员按中文拼音排序（MySQL `utf8mb4_zh_0900_as_cs`；Redis 会话用 `Collator(Locale.CHINA)`；纯本地角色集排序后分页）。新增默认设计规则：后续功能的时间/人员列必须排序、人员字段称工号并按昵称+工号展示，写入 `AGENTS.md`、初始化模板、`system-design` 技能、设计/开发文档与回归清单。
- **用户说明与质量门禁（Task31、Task32）**：操作指南、更新说明、README 与初始化生成文档同步最终皮肤、工号、管理员 `admin`、排序、人员展示、字段命名和初始化日志清理口径；`frontend_contract.py` 增加全站列排序接入、前后端白名单键对账、`employeeId` 属性/DDL 与旧口径残留检查，`sql_contract.py` 校验内置 `admin/慕斯` 种子；新增 `MousseSortUtilsTest` 3 项、`PersonNameUtilsTest` 3 项，后端单测共 31 项；`vue-tsc` 基线由 173 调低到 169。
- **验证摘要**：最终后端 31 单测/打包通过并重启本机实例；更新后的脚本在隔离临时 MySQL 8 库实跑并重跑增量幂等后已删除临时库；真实 HTTP 验证登录、筛选、拼音/时间排序、角色成员、工单展示及新增/更新/删除使用 `employeeId`；Chromium 实测排序升降序、重置清箭头及树表顺序、顶栏/工单/在线/指南/更新日志；前端 lint 0 error/247 warning（上限 252）、typecheck 169/169、构建通过，静态契约 5/5、模板自测 140 项、文档钩子通过。仅本地提交，未 push/tag/Release，人工复核结论仍为待用户确认。

### 新增

- 建立慕斯 `0.1.0` 后台管理领域模板：`mousse` 为独立分支，保留自身提交历史，不合并或重写 Cocoa `main`。
- 后端多模块根目录 `backend/`（沿用 `ruoyi-admin` 等上游 Maven 子模块名），提供若依原生用户、角色、菜单、部门、岗位、字典、参数、公告已读、日志、定时任务与监控能力，连接与密钥由环境变量占位。
- 独立示例模块 `backend/ruoyi-demo`：`/demo/ticket` 列表、详情、提交、编辑、取消、受理、驳回、完成八接口；三角色数据范围、状态机、带原状态/归属的 CAS 条件更新、同事务时间线、业务错误码与 JUnit 5/Mockito 单测。
- 幂等数据库脚本 `backend/sql/ry_20260417.sql`、`quartz.sql`、`mousse_v0.1.0.sql`：若依原生基线、示例表、四组字典、三个示例角色、固定菜单 2000–2008 与授权；不包含示例账号、弱口令或组织数据。
- Vue 3 前端 `frontend/`：账号登录、可选注册、锁屏、静态欢迎首页、公告铃铛与已读、皮肤与外观抽屉、更新日志、个人中心及原生管理/监控页面，仅面向桌面浏览器与窄窗口。
- 原创慕斯品牌资产：应用图标与 favicon、四枚风味徽记、五套皮肤（原味不铺底，香草奶油/抹茶/莓果/海盐各有亮暗成对的低对比柔光抽象 SVG 背景）、默认中性雾光矢量登录底、慕斯一笔波纹加载指令与中性叠放表格卡片空态；明暗支持跟随系统/浅/深并尊重 `prefers-reduced-motion`。
- 示例工单前端：六项筛选与分页、加载/错误重试/空态、新建/编辑弹窗、详情抽屉与时间线、取消/受理/驳回/完成动作确认与备注校验、权限/状态/归属按钮控制、409 冲突刷新与防重复提交。
- 最小通用 Docker Compose：MySQL 8、Redis 7、后端、Nginx 前端四服务从源码构建；环境变量占位、外置只读配置、非 root 后端、健康检查、Nginx 只读头像直链与附件路径限制。
- 项目管理体制：完整 `AGENTS.md`（定位、文档体系、交互协议、开发工作流、人工复核门禁、DoD、红线）；`doc/system-develop/` 的开发指南、测试策略、技术债、回归清单、本地重建、部署与上线检查；`doc/history-version/` 归档机制。
- 受跟踪的 `.agents/skills/`：`project-init` 领域模板初始化、`system-design` 需求设计、`local-dev-runbook` 本地运行、`leader-code-review` 一次性评审；`.agents/hooks/` 版本标注、CSV 列一致性、模板初始化自测与钩子自测。
- 模板初始化：`.template-version`、`.template-manifest.json` 与 `project-init/scripts/init_project.py` 把默认品牌/版权/路径替换为新项目身份并重置中文 CHANGELOG，写入一次性收尾状态，拒绝覆盖已有项目。
- 初始化收尾自动化：`project-init/scripts/finalize_project.py`（清单 `finalizer` 入口）读取访谈定位 `--summary`、登录品牌语 `--tagline`、日期 `--release-date`，先完整预检且不写入；`--apply` 生成项目专属 README/AGENTS（含人工复核门禁）/CONTRIBUTING/releaseNotes/Issue 与 PR 模板/实现指南与测试报告待办，改写登录页、首页定位与工作台特性标题、package 描述；把示例原始设计归档到 `doc/examples/demo-ticket/` 并生成 `doc/system-design/` 待办骨架（两份 CSV 只有表头）；改写 system-develop 模板条件说明；移除 `project-init`、`check_template.py`、模板 Issue 外链、状态与 CI 模板任务。写入前做锚点与残留校验，失败不落盘；`.agents/skills/project-init/assets/` 为可审阅的文档模板资产。
- 契约解耦：`version_contract.py` 只守产品四源版本与中文 CHANGELOG；`permission_contract.py` 优先读取正式权限矩阵，初始化待办骨架无示例权限时回退参考矩阵；保留的 `system-design`/`local-dev-runbook`/`leader-code-review` 技能改为项目中性描述并随第一阶段替换品牌，`frontend_contract.py` 去掉模板与旧业务专属分支。
- 工程 E2E 资产：`e2e/run.py` 分层统一入口；五项静态契约（版本四源/模板状态、SQL 数据边界与幂等、权限四方对账、前端设计系统与挂载点、Vue SFC 结构点检）；本地真实 HTTP 生命周期场景 `demo_ticket_lifecycle.py` 与标准库客户端。
- CI：文档钩子、静态契约、模板初始化自测、后端单测/打包/覆盖率汇总与 surefire/JaCoCo 报告产物、前端 lint/typecheck/构建与 Compose 配置、卫生扫描、版本/中文变更日志及标签一致性。
- 开源模板配套：中文 MIT `LICENSE`（Copyright (c) 2026 SpeakingBottle）、`CONTRIBUTING.md`、Issue/PR 模板、`.editorconfig`、`.gitattributes`、`.dockerignore` 与 `README.md`。

### 变更

- 产品版本在 `backend/pom.xml`、`frontend/package.json`、`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts` 保持一致为 `0.1.0`；模板源 `.template-version` 同步。
- 开发工作流将**人工复核**设为独立硬性门禁：开发与受影响自测完成后停下，由用户按操作路径复验并明确确认，之后才允许全量验证、冻结、归档与发布；DoD、交互协议与测试策略同步。Cocoa `main` 的通用工作流同步加入该门禁。
- 后端通用行为统一：上传不写业务归属；操作日志使用原生业务类型；用户搜索保持通用；部门使用标准字段；默认连接与密钥由环境变量占位。
- 前端通用外壳与原生页面统一：普通标题输入、完整部门树、通用用户选择器、`MousseEmpty` 空态与慕斯加载指令；类型棘轮基线收紧至实测值，新写/重写文件为 0 error。
- 中文用户更新日志与工程 CHANGELOG 分工明确；`.gitignore` 只忽略 `__pycache__` 等生成缓存，`.agents/skills` 与 `.agents/hooks` 作为治理资产受版本控制。
- 初始化品牌阶段现同步替换保留的 `.agents` 技能/钩子说明中的品牌词（`project-init` 工具自身与待删模板自测除外），并记录状态供收尾器读取；模板自测扩展为 init → finalize 两阶段参考项目全流程，共 **124 项检查**。

- 模板迭代分支由 `mousse` 重命名为 `admin-penal`（仅本地改名，不涉及远端）。
- 项目图标与加载动效精简：五枚品牌徽记统一为圆角底板加单色内芯，favicon 与默认标识同源；首屏与全站 `v-loading` 改为单笔圆头波纹；换肤时浏览器标签页图标随侧栏标识同步更新。
- 登录与注册页对齐单卡居中形态，移除项目介绍、品牌语与特性清单；页脚版权位只显示「系统版本 vX.Y.Z」。
- 页面布局与主题机制对齐质量审核系统：管理页统一报头、操作行收进报头右侧、筛选带栅格、列表表格卡片面与吸顶表头；装饰皮肤补齐首页卡片浮起与页头说明可读性；锁屏、注册背景沿用当前皮肤艺术图。
- 顶栏新增操作指南入口（新标签页打开独立 `/guide` 整页，支持目录、检索与返回系统）；首页欢迎块精简为问候、品牌、版本与主题入口，快捷入口改为与质量审核系统一致的一排白色胶囊并支持个人配置（点选、拖动排序、改名、最多 12 个、恢复默认，本机按账号保存），移除「模板特性」。
- 菜单与基线清洗：去掉系统工具目录（表单构建/代码生成/系统接口）及其按钮、common 授权、`gen_table*` 表定义与死代码 `GenConstants`；示例模块目录 `order_num` 调为 1，排在静态首页之后、系统管理之前。
- 基线 SQL 内置数据改为慕斯口径：根部门「慕斯科技」、管理员登录账号 `mousse`（昵称「慕斯管理员」）、占位邮箱与作者 `mousse`；删除无运行时引用的残留参数 `sys.index.skinName` 与 `sys.index.sideTheme`，参数设置保留实际生效的 7 项。
- 初始化收尾器改为固定清理示例模块（`ruoyi-demo` 前后端、POM 登记、示例增量 SQL、类型出口、Dockerfile/Compose 引用、本地 E2E 场景）与操作指南（页面、顶栏入口、`/guide` 路由），首页随新项目保留并随品牌改名；模板生成文档、Issue 模板、静态契约与模板自测同步新口径。
- 第二轮复核的列表与空态口径：示例工单页去掉私有工具栏、刷新列表按钮与独立表格卡片包裹，“新建工单”收进 `MoussePageHeader` 右上角 `#actions`；筛选带复用 `ms-filter-form` / `ms-filter-actions`，表格直接使用原生 `el-table` 与公共 `ms.scss`，状态列、行操作统一小号 `ms-operation-btn` 与“更多”下拉，筛选无匹配时在 `MousseEmpty` 下提供“重置筛选”。`MousseEmpty` 改为背卡+主卡圆点/虚线行/落影的中性表格卡片插画；首页快捷入口配置空栏改为纯文字，操作指南无结果也改用 `MousseEmpty`，源码不再散落原生默认灰云。
- 登录、注册、锁屏与四套风味皮肤背景重绘为克制的高级柔光抽象：默认登录底 `login-mousse.svg` 改中性冷灰蓝雾光色晕（暗色压深海军蓝遮罩）；香草奶油与莓果改柔焦丝缎褶皱（暗色压低高光、加大模糊并降低叠层透明度）；抹茶改浅绿/墨绿大面积柔焦色场加极淡山脊线；海盐改蓝白/深海蓝斜向柔焦冷光束。登录/注册/锁屏的装饰皮肤直接用当前亮暗 `--ms-skin-page-art`，移除旧的暗色重复纹理叠层；`skins.ts` 说明与 `skin.scss` 菜单文字、激活态、筛选带/页头投影规则对齐质量审核系统并限定在非 default 皮肤。
- 用户管理补齐组织维度：筛选区新增“科室”树（`queryParams.deptId`，根有下级时提升展示，一级部门包含其下科室）与“角色”下拉（`roleKey`）；列表列改为“部门 / 科室 / 角色”，后端沿用列表派生列；前端 `buildListParams()` 合并 `params.roleKeys` 并服务列表与导出。`SysUserMapper.xml#selectUserList` 在部门过滤后、数据范围前用 `EXISTS` 按启用且未删除角色的 `role_key` 过滤，避免多角色用户重复行；详情抽屉同步“部门/科室”标签，管理页说明与操作指南更新。清理该 Mapper 中与模板无关的残留业务注释。
- 静态契约 `frontend_contract.py` 增加第二轮回归守护：工单报头动作位置、无私有工具栏/刷新列表/卡片类、公共筛选与原生表格复用、加载后空态、MousseEmpty 叠放卡片结构、全站不散落 `el-empty`、用户科室/角色筛选与列表导出共用参数、初始密码兼容 `msg/data`、Mapper `roleKeys` 的 `EXISTS` 位置与状态条件。

### 修复

- 默认原味暗色整页灰底：登录页 scoped 块中的全局根状态后代选择器被当前 Vue SFC/Sass 编译链错误降为 `html.dark` 并泄漏到全站；已将登录页皮肤/暗色覆盖移到独立非 scoped 样式块并按 `.login-*` 限定，新增静态契约防回归。
- 未登录访问登录页误弹“登录状态已过期”及注册开关读取错误：SecurityConfig 仅精确匿名放行 `GET /system/config/configKey/sys.account.registerUser`，其它系统参数仍需认证；登录页兼容原生 `AjaxResult.success(String)` 将配置值放在 `msg` 的契约。
- 浏览器控制台开发态警告：覆盖 loading 指令前清理 Element Plus 同名注册；首页本地引入 `MousseChangelog`，版本按钮可正常打开更新日志；v-loading 改为保留 Element Plus 遮罩并后置替换原创漩涡 SVG，规避库内 `innerHTML` 与默认子节点同时存在的警告。
- 真实 HTTP E2E 脚本与 RuoYi `TableDataInfo` 顶层 rows/total、列表 description 为空占位、处理中编辑 409 对齐，并修正申请人可见性断言。
- Jackson 3 下 VO 工单/日志主键直接为 Java 字符串输出；示例异常处理器提高优先级，400/403/404/409 不被全局 500 覆盖。
- Windows 非 UTF-8 控制台/管道：`init_project.py` 输出含 `©` 的品牌计数在写入前触发 GBK `UnicodeEncodeError`，`e2e/run.py -v` 回放子进程中文输出时也会因替换字符编码失败；两者显式统一 UTF-8 标准输出，`run.py` 给 Python 子进程注入 `PYTHONIOENCODING/PYTHONUTF8`，模板自测子进程同样使用 UTF-8 环境。
- 用户管理新增弹窗的初始密码未回填：后端 `getConfigKey` 按原生契约把字符串值放在 `AjaxResult.msg`、`data` 为空，前端只读 `data` 得到空值；现兼容 `data` 优先、缺失时退回 `msg`（实测新增弹窗回填本地初始化配置的默认占位口令）。新增角色筛选项收窄为具备非空 `roleKey/roleName` 的角色，避免新增 1 条 `vue-tsc` 错误使门禁超出基线。

### 安全

- 仓库不包含真实密钥、口令、Token、客户数据、生产配置或私有网络地址；部署示例只提供占位值。
- 示例接口方法级权限、Service 数据范围与归属校验双门禁；无范围 fail-closed；前端隐藏按钮不代替后端鉴权；管理员编辑仍限申请人本人。
- Nginx 仅放行只读头像 `/prod-api/profile/avatar/`，其余 `/prod-api/profile/` 返回 403；Compose 不对外发布后端、MySQL、Redis 端口。

### 验证

- 后端 `mvn -B -ntp test` 25 通过、打包并真实启动；前端 lint（0 error/249 warning）、typecheck（173/基线173）、`build:prod`；`e2e/run.py static` 5 项通过；模板自测 **140 项通过**（含收尾预检零写入、独立残留复扫、重复收尾拒绝与收尾后钩子/契约）。
- 初始化收尾实跑（独立临时副本，项目“星图 / StarAtlas / staratlas”）：两阶段预检与 `--apply` 成功，旧品牌与模板机制残留扫描除 CHANGELOG 溯源外为零；收尾后 `e2e/run.py static -v` **5/5**（Vue SFC 86 文件）、`mvn -B -ntp test` **25 通过**、前端 lint 退出 0（0 error/252 warning）、typecheck 退出 0（173/基线 173）、`npm run build:prod` 成功。该临时派生仅作构建与静态验证，未启动浏览器，不代表用户人工验收。
- 专用测试实例真实 HTTP `demo_ticket_lifecycle.py` 通过 19 项断言；Chromium 桌面 1440×900 人工复核五皮肤×明暗、登录页明暗、抹茶暗色示例工单列表与刷新加载漩涡，修复后已查看路径控制台 0 error/0 warning。证据、人工复核范围及未覆盖的 Docker 实跑见 `doc/v0.1.0-test-report.md` 与 `doc/system-develop/tech-debt.md`。
- Task16–20 复核反馈验证：后端 25 单测、打包成功并重启本机 8080 实例；三份 SQL 在临时库与本机新 `mousse` 库实跑通过（31 表、7 参数、`mousse/慕斯管理员`、根菜单 示例模块:1/系统管理:2/系统监控:3、工具菜单与 `gen_table*` 为 0）；前端 lint 0 error/249 warning、typecheck 173/173、build 成功；静态契约 5/5、`check_template.py` 140 项通过；Chromium 实测居中单卡登录、`mousse` 登录、首页胶囊快捷入口、用户管理报头/筛选带/卡片表格、换抹茶后 favicon 更新与 `/guide` 操作指南。等待用户人工复核，未 push/tag/Release。
- Task22–26 第二轮复核反馈验证（2026-12-26）：`mvn -B -ntp test` 25 通过，重新打包 `ruoyi-admin.jar` 87,792,631 字节并重启本机 8080；`/captchaImage` 200 且验证码恢复开启。最终前端 `lint` 0 error/249 warning、`typecheck` 173/173、`build:prod` 成功（22.82s）；`e2e/run.py static -v` 5/5（Vue SFC 87 文件），新增回归断言对旧快照 `2bdfbe9` 临时副本实跑报 17 条诊断、对当前实现通过；文档钩子与 18 项自测通过，`check_template.py` 140 项通过；9 张背景 SVG XML 解析通过。真实本机 MySQL+重启后 HTTP 验证科室子树、角色、叠加 11 组查询；Chromium 1440×900 实测示例工单右上角新建/无工具栏刷新、新空态与重置、抹茶浅/海盐暗背景、用户管理科室与角色下拉/叠加/重置/新增弹窗密码回填，并查看默认/抹茶登录及首页五皮肤×明暗。科室多级组织与临时账号仅为本机复核夹具、不在 SQL/提交中；完整五皮肤内页×明暗、窄窗/键盘/减少动效、Docker 实跑未执行。仍等待用户人工复核确认，不声明交付完成，未 push/tag/Release。
