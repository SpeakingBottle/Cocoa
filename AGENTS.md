# AGENTS.md · 慕斯（Mousse）

> 智能体与贡献者工作指引：项目理解 + 文档体系 + 交互协议 + 开发工作流 + 质量门禁。
> 机制深潜见 `doc/system-develop/project-development.md`；版本记录见 `doc/history-version/` 与 `CHANGELOG.md`。

## ① 项目理解

- **定位**：慕斯是 Cocoa 在后台管理方向的**领域项目模板**。它自身就是可运行、可迭代的默认后台，也是派生新后台项目的起点；从模板新建项目先使用 `.agents/skills/project-init` 更换默认品牌、文案与元数据并完成项目定位，慕斯模板自身不在源仓库运行初始化。
- **技术栈**：Spring Boot 4.0.8 / Java 17 / MyBatis / Redis / MySQL 8；Vue 3.5 / TypeScript / Vite 6 / Element Plus 2.13 / Pinia。顶层 `backend/` 是 Maven 多模块根，`frontend/` 是 Vue 工程；`backend/ruoyi-admin` 等 Maven 子模块名沿用上游，不因顶层目录改名再改内部构件名。
- **核心资产**：若依原生用户、角色、菜单、部门、岗位、字典、参数、公告、日志与监控；独立示例模块 `backend/ruoyi-demo` / `frontend/src/views/demo/ticket` 演示工单 `demo_ticket` 的提交、受理、驳回、完成、取消与时间线；原创五皮肤、明暗、加载、空态与登录视觉。
- **默认角色**：`admin` 全部权限；`demo_requester` 仅本人申请可新建/查看/编辑待受理/取消；`demo_handler` 可看待受理池并受理、完成本人受理单；`demo_manager` 可看全部并驳回待受理单。`admin` 可代办动作但编辑仍只限申请人本人，详见 `doc/system-design/04-permission-matrix.csv`。
- **版本与模板**：产品版本 `0.1.0` 的四处来源是 `backend/pom.xml`、`frontend/package.json`、`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts`；模板状态由 `.template-version`、`.template-manifest.json` 与 `project-init` 标识。`main` 是 Cocoa 主分支，`mousse` 为无共同历史的独立分支，不合并、不重写 `main`。
- **边界**：只做桌面 Web 后台与响应式窄窗口，不含独立移动 H5、第三方登录或工作台、原企业内部业务/字段/角色/数据、离线升级回滚或组织初始化脚本；不引用私有地址、真实凭证与客户资料。

## ② 文档体系

| 文档 | 用途 |
|---|---|
| `doc/system-design/` | **系统设计真源**：数据字典、页面设计、业务流程、权限矩阵；改代码同步改对应处，业务语义冲突以这里为准 |
| `doc/system-develop/` | **系统开发文档**：机制深潜、测试策略、技术债、回归清单、本地重建、部署、上线检查；按需 Grep 小节再读，不整读大文件 |
| `doc/history-version/` | **历史版本归档**：已验收归档版本的实现指南与测试报告；归档不改写，新项目初始化后不继承模板自身归档 |
| `doc/vX.Y.Z-implementation-guide.md` / `doc/vX.Y.Z-test-report.md` | **进行中版本**的实现指南与测试报告，位于 `doc/` 根；版本收尾时移入 `doc/history-version/` 对应子目录 |
| `e2e/` | 可复跑工程资产：统一入口 `run.py`、静态契约、本地场景脚本；不是临时脚本堆放处 |
| `.agents/skills/` | 随仓库治理资产：`project-init` 初始化新项目；`system-design` 需求与设计；`local-dev-runbook` 本地启停排障；`leader-code-review` 一次性验收评审。按需加载，不是版本归档 |
| `.agents/hooks/` | 仓库卫生钩子与自测：版本演进标注、CSV 列一致性、模板初始化自测；说明见其 README |
| `AGENTS.md` / `CHANGELOG.md` / `CONTRIBUTING.md` | 智能体与贡献者入口 / 中文工程变更日志 / 模板仓库贡献说明 |

**文档规则**

1. 活文档只写当前口径，不叠加“本版新增/修改/反馈编号”等演进旁注；演进只进实现指南、`doc/history-version/` 与 `CHANGELOG.md`。
2. 影响接口、字段、状态机、权限、范围的决定先在实现指南对应 Task 留记录；代码与测试冻结后在收口步骤一次性同步回四件套、开发文档与用户说明。
3. 同一语义一个权威出处：皮肤看 `frontend/src/config/skins.ts`；权限看菜单 SQL + 方法注解 + 权限矩阵；版本号看四处单一来源；模板默认值看 `.template-manifest.json`。
4. 归档文档只追加勘误，不覆盖原文；原型图只用于开发期确认，归档时清理。
5. 文件名与路径变更必须全仓同步，文档中的命令必须可在当前仓库真实执行。

## ③ 交互协议

- 方案先确认后执行；纯文档同步与已确认 Task 内的实现无需反复确认。用户明确要求按已确认方案连续推进时，Task 之间不逐次停顿；进入人工复核、发布或不可逆操作时停下。
- **Task 闭环**：先读对应设计与既有机制 → 实现 → 受影响测试/静态契约 → 必要本地验证 → `git diff --check` → 中文提交 → 简要汇报。每个 Task 完成即本地提交，消息形如 `vX.Y.Z: TaskN 摘要`。
- **自动提交范围**：仅本地提交；push、tag、GitHub Release、修改默认分支或仓库设置、删除远端分支等对外动作必须单独获得明确授权，审批一个场景不代表长期授权。
- **不可逆操作**：清理非本次创建的数据或文件、删除数据库卷、覆盖未提交改动、发布/合并/删分支，先说明精确范围并取得同意；禁止提交 DROP、清空、密钥、真实客户数据或生产配置。
- **会话卫生**：批量读、Grep 定位读行段；不整读大型文档；不把本机私有工作稿、缓存或临时验证脚本提交进仓库。
- **先验证再声明**：报告命令、实测结果与未执行边界；未跑 Docker、浏览器或真库就明确说未跑，不用推断代替证据。
- **范围纪律**：用户将后续 Task 计划内行为误当 bug 时说明这是计划内容，不提前实现也不打乱顺序；新发现不属于当前版本记待办，不顺手夹带。
- 与用户默认中文交流，文档、提交、用户向更新说明用中文。

## ④ 开发工作流

### 1. 需求与设计

- 使用 `system-design` 技能，按阶段 0–5 产出并逐阶段确认：范围 → 数据字典 → 页面设计 → 业务流程 → 权限矩阵 → 实现指南。
- 实现指南必须 Task 化：每个 Task 有目标、涉及文件、步骤、验证与提交命令；明确本版不做事项。

### 2. 版本准备

- 从默认分支拉 `feature/vX.Y.Z` 或 `fix/vX.Y.Z`；慕斯模板自身当前在 `mousse` 分支迭代，派生新项目完成初始化后按该项目的默认分支规则执行。
- 同步版本号单一来源并明确交付面；发布前 `CHANGELOG.md` 定稿，发布后归档再开下一版本。

### 3. 开发实现

- 按 Task 顺序编码；不提前做后续 Task，不跳过验证。开发期只跑受影响范围，改公共契约时纳入直接使用方，不做无关全量探测。
- 修 bug 先补能复现的回归断言并确认红灯→绿灯；改状态机/Service 同步增改单测；改 `.vue` 跑 `node e2e/vue_sfc_check.cjs`；改 SQL/权限/版本同步相应静态契约。
- 改后端且服务正在运行需重新打包并只重启本次实例；改品牌或皮肤先看 `skins.ts`、`--ms-` 令牌与 `project-init` 的替换边界。
- 新增能力放独立模块 `backend/ruoyi-<模块>` 与 `com.ruoyi.<模块>`，不塞回原生 `ruoyi-system` / `ruoyi-admin`；示例模块是参考实现，不是唯一可写位置。

### 4. 验证审查与文档收口

1. 开发期按 `testing-strategy.md` 跑受影响检查并记录证据；版本冻结后在最终代码上跑一次全量后端测试与打包、前端 lint/typecheck/生产构建、`e2e/static`、Compose 配置，以及适用的真实数据库/E2E/浏览器验收与回归清单。
2. 需要独立评审时由用户明确触发 `leader-code-review`，一次性报告逐条处理，用完即删。
3. 冻结后用集中步骤同步四件套、开发文档、`frontend/src/config/releaseNotes.ts` 用户说明与 `CHANGELOG.md`；实现指南与测试报告补齐最终计数、产物、实测证据与未覆盖边界。
4. 文档改动只跑文档钩子、静态契约与 `git diff --check`；若须改代码或测试，回到步骤 1，在最终产物重跑受影响测试和完整检查。
5. 收口时做发布前自查：代码与设计同口径、无死代码、无秘密、无旧品牌/私有引用残留；用户明确验收后才能进入发布。

### 5. 归档

- 将在飞实现指南、测试报告移入 `doc/history-version/implementation-guide/` 与 `test-report/`，文件名不变；清理本版原型与临时报告。
- 用户向更新日志保留当前与必要历史版本；工程 CHANGELOG 用中文标题与中文说明，版本日期与变更范围清晰。
- 全仓 grep 旧路径/旧口径、版本标注门禁与 `git diff --check` 通过。

### 6. 发布（须另行授权）

- 更新版本元数据 → 打 `vX.Y.Z` tag → push → GitHub Release 正文取 CHANGELOG 对应节 → 合入目标分支并确认结果；慕斯模板自身不自动合并 `main`。
- 仅本地提交、仅打 tag 或仅创建 Release 都不算完成发布。

### 任务完成定义（DoD）

- [ ] 实现符合已确认设计；偏离已记录原因并获确认。
- [ ] 受影响测试、静态契约和静态检查通过；修 bug 有回归断言；未执行项写明原因。
- [ ] 影响后续开发的语义与验证证据已记录，相关活文档/用户说明同步到当前口径。
- [ ] `git diff --check` 通过；无冲突标记、秘密、原业务私有内容或本机临时产物。
- [ ] 中文提交信息符合约定；工作树只剩预期改动。

## ⑤ 质量门禁与编码约定

- **后端**：Java 17，`com.ruoyi` 基础包；Controller 权限用 `@PreAuthorize("@ss.hasPermi('...')")`；请求 DTO 只收可写字段、VO 不直接暴露实体；Long 主键对前端一律输出字符串；业务异常返回有意义业务码并有独立 handler。
- **状态与数据**：Service 显式数据范围，列表/详情/动作同样校验，空范围返回空集；状态更新带原状态/归属条件检查影响行数，变更与日志同事务，冲突 409 不写日志；分页只作用于列表查询，参考 `project-development.md` 的 PageHelper 陷阱。
- **SQL**：增量幂等、按 `role_key`/唯一语义定位、规划菜单 ID 段；不建示例账号或弱口令，不写组织表；改表结构同步数据字典与部署挂载；执行过的版本脚本不原地改写。
- **前端**：Vue 3 `<script setup lang="ts">`、组合式 API、Pinia；新代码不用 `any`；原生页面既有类型由 `typecheck-baseline.json` 棘轮管理，ESLint warning 上限在 `package.json`，两者只降不升，新增/重写文件为 0 error。
- **设计系统**：令牌前缀 `--ms-`、类前缀 `ms-`；颜色优先 `--el-*` 与皮肤变量，风味规则只命中 `html[data-skin]:not([data-skin='default'])`；功能图标沿用原生通用 SVG，品牌美术为原创矢量；无障碍、内联错误、防重复提交、`prefers-reduced-motion` 是完成标准。
- **自动化门禁**：CI 包含后端单测/打包与覆盖率汇总、仓库版本标注与 CSV/静态契约、模板初始化自测、前端 lint/typecheck/构建、部署配置与卫生扫描。重复出错的约定升级为脚本，基线只许调低；技术债如实记入 `doc/system-develop/tech-debt.md`。
- **测试分层**：单测（JUnit 5 + Mockito）→ 静态契约（`e2e/run.py static`，进 CI）→ 本地真实服务场景与数据库校验（`e2e/run.py local`）→ 浏览器与容器人工验收。禁止用单测冒充真库或浏览器证据。

## ⑥ 安全与发布红线

- 不提交密钥、口令、Token、真实客户数据、生产配置或带口令的 `.env`；示例只能占位，真实值由部署环境注入。
- 不恢复第三方登录、移动 H5、原企业内部业务或已明确排除的内部技能与交付方式；不携带原仓库 git 历史、内部地址、人员名单或客户资料。
- 不提交私有工作稿、本机智能体缓存、`target/`、`node_modules/`、`dist/`、日志或上传内容；`.agents/skills`、`.agents/hooks` 的规则与脚本必须受跟踪，仅忽略生成缓存。
- 对外发布、默认分支、远程可见性与模板设置由维护者另行确认后手动执行。
