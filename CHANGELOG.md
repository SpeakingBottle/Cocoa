# 变更日志

本文件记录慕斯模板自身的工程变更，使用中文标题与中文说明；面向使用者的版本说明在 `frontend/src/config/releaseNotes.ts`。由 `project-init` 派生的新项目会重置本文件并从自己的 `[未发布]` 开始，只保留模板溯源。

## [未发布]

### 新增

- 建立慕斯 `0.1.0` 的后台管理领域模板基线：`mousse` 是独立分支，保留自身提交历史，不合并或重写 Cocoa `main`。
- 后端多模块根目录 `backend/`（内部沿用 `ruoyi-admin` 等上游 Maven 子模块名），清洗原业务包、控制器、服务、映射与资源；保留若依原生用户、角色、菜单、部门、岗位、字典、参数、公告已读、日志、定时任务与监控能力。
- 独立示例模块 `backend/ruoyi-demo`：`/demo/ticket` 列表、详情、提交、编辑、取消、受理、驳回、完成八接口；三角色数据范围、状态机、带原状态/归属的 CAS 条件更新、同事务时间线、业务错误码与 25 个 JUnit 5/Mockito 单测。
- 幂等数据库脚本 `backend/sql/ry_20260417.sql`、`quartz.sql`、`mousse_v0.1.0.sql`：清洗后的原生基线、示例表、四组字典、三个示例角色、固定菜单 2000–2008 与授权；不写示例账号、弱口令或组织数据。
- Vue 3 前端 `frontend/`：账号登录、可选注册、锁屏、静态欢迎首页、公告铃铛与已读、皮肤与外观抽屉、更新日志、个人中心及原生管理/监控页面；去除原业务页面、组件、第三方登录与移动 H5。
- 原创慕斯品牌资产：应用图标与 favicon、四枚风味徽记、五套皮肤（原味/香草奶油/抹茶/莓果/海盐）亮暗成对原创 SVG 背景、分层奶油波浪登录背景、慕斯漩涡加载指令与空甜品杯空态；明暗支持跟随系统/浅/深并尊重 `prefers-reduced-motion`。
- 示例工单前端：六项筛选与分页、加载/错误重试/空态、新建/编辑弹窗、详情抽屉与时间线、取消/受理/驳回/完成动作确认与备注校验、权限/状态/归属按钮控制、409 冲突刷新与防重复提交。
- 最小通用 Docker Compose：MySQL 8、Redis 7、后端、Nginx 前端四服务从源码构建；环境变量占位、外置只读配置、非 root 后端、健康检查、Nginx 只读头像直链与附件路径限制。
- 恢复并实例化项目管理体制：完整 `AGENTS.md`（定位、文档体系、交互协议、开发工作流、DoD、红线）；`doc/system-develop/` 的开发指南、测试策略、技术债、回归清单、本地重建、部署与上线检查；保留 `doc/history-version/` 归档机制。
- 恢复受跟踪的 `.agents/skills/`：`project-init` 领域模板初始化、`system-design` 需求设计、`local-dev-runbook` 本地运行、`leader-code-review` 一次性评审；`.agents/hooks/` 版本标注、CSV 列一致性、模板初始化自测与钩子自测。
- 模板初始化：`.template-version`、`.template-manifest.json` 与 `project-init/scripts/init_project.py` 把默认品牌/版权/路径替换为新项目身份并重置中文 CHANGELOG；初始化后删除模板专属入口，避免误改模板源或覆盖已有项目。
- 工程 E2E 资产：`e2e/run.py` 分层统一入口；五项静态契约（版本四源/模板状态、SQL 数据边界与幂等、权限四方对账、前端设计系统与挂载点、Vue SFC 结构点检）；本地真实 HTTP 生命周期场景 `demo_ticket_lifecycle.py`。
- CI 恢复并深化：文档钩子、静态契约、模板初始化自测、后端单测/打包/覆盖率汇总与 surefire/JaCoCo 报告产物、前端 lint/typecheck/构建与 Compose 配置、卫生扫描、版本/中文变更日志及标签一致性。
- 开源模板配套：中文 MIT `LICENSE`（Copyright (c) 2026 SpeakingBottle）、`CONTRIBUTING.md`、Issue/PR 模板、`.editorconfig`、`.gitattributes`、`.dockerignore` 与 `README.md`。

### 变更

- 产品版本在 `backend/pom.xml`、`frontend/package.json`、`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts` 保持一致为 `0.1.0`；模板源 `.template-version` 同步。
- 后端恢复通用行为：上传不再写业务归属；操作日志使用原生业务类型；用户搜索不再带内部角色过滤；部门去掉内部缩写；默认连接与密钥由环境变量占位。
- 修复真实运行契约：Jackson 3 下 VO 工单/日志主键直接为 Java 字符串输出；示例异常处理器提高优先级，400/403/404/409 不再被全局 500 覆盖。
- 前端清理原生页残留业务列、筛选与页头 teleport；恢复普通标题输入、完整部门树、通用用户选择器；类型棘轮基线从继承水位降至实测值，新写/重写慕斯文件为 0 error；清理无用业务样式和旧美术引用。
- 中文更新日志与用户更新说明只描述慕斯自身；`NOTICE` 与私有盘点稿 `doc/admin-template/` 移除；`.gitignore` 取消忽略整个 `.agents/`，仅忽略 `__pycache__` 等生成缓存。

### 修复

- 浏览器实测发现默认原味暗色整页灰底：登录页 scoped 块中的全局根状态后代选择器被当前 Vue SFC/Sass 编译链错误降为 `html.dark` 并泄漏到全站；已将登录页皮肤/暗色覆盖移到独立非 scoped 样式块并按 `.login-*` 限定，新增静态契约防回归。
- 修复未登录访问登录页误弹“登录状态已过期”及注册开关读取错误：SecurityConfig 仅精确匿名放行 `GET /system/config/configKey/sys.account.registerUser`，其它系统参数仍需认证；登录页兼容原生 `AjaxResult.success(String)` 将配置值放在 `msg` 的契约。
- 消除浏览器控制台开发态警告：覆盖 loading 指令前清理 Element Plus 同名注册；首页本地引入 `MousseChangelog`，版本按钮可正常打开更新日志；v-loading 改为保留 Element Plus 遮罩并后置替换原创漩涡 SVG，规避库内 `innerHTML` 与默认子节点同时存在的警告。
- 真实 HTTP E2E 脚本与 RuoYi `TableDataInfo` 顶层 rows/total、列表 description 为空占位、处理中编辑 409 对齐，并修正申请人可见性断言。

### 安全

- 仓库不包含真实密钥、口令、Token、客户数据、生产配置、私有内网地址、被排除的内部技能或 `CLAUDE.md`；部署示例只提供占位值。
- 示例接口方法级权限、Service 数据范围与归属校验双门禁；无范围 fail-closed；前端隐藏按钮不代替后端鉴权；管理员编辑仍限申请人本人。
- Nginx 仅放行只读头像 `/prod-api/profile/avatar/`，其余 `/prod-api/profile/` 返回 403；Compose 不对外发布后端、MySQL、Redis 端口。

### 验证

- 后端 `mvn -B -ntp test` 25 通过、打包并真实启动；前端 lint（0 error/252 warning）、typecheck（173/基线173）、`build:prod`；`e2e/run.py static` 5 项通过；模板初始化自测 57 项通过；专用测试实例真实 HTTP `demo_ticket_lifecycle.py` 19 项断言通过。
- Chrome/Chromium 桌面 1440×900 实测五皮肤×明暗、登录页明暗、抹茶暗色示例工单列表与刷新加载漩涡，修复后已查看路径控制台 0 error/0 warning。详细证据、截图索引及未覆盖的 Docker 实跑/完整人工矩阵见 `doc/v0.1.0-test-report.md` 与 `doc/system-develop/tech-debt.md`。
