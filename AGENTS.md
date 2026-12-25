# AGENTS.md · 慕斯（Mousse）

本文件面向在本仓库工作的智能体与贡献者。慕斯是一个独立开源的后台管理模板，不是任何企业内部系统的开发指引。

## 定位与边界

- 产品名 **慕斯 / Mousse**，版本从 `0.1.0` 起步；许可证 MIT，Copyright (c) 2026 SpeakingBottle。
- 顶层目录：`backend/` 后端多模块根、`frontend/` 前端、`deploy/` 容器部署、`doc/` 设计与开发文档。`backend/` 内部的 `ruoyi-admin`、`ruoyi-system` 等是沿用上游的 Maven 子模块名，不要因为顶层已改名而再改它们。
- 原生若依能力位于基础模块；新业务必须放入独立的 `backend/ruoyi-<模块>` 与 `com.ruoyi.<模块>` 包，不得把业务代码塞回 `ruoyi-system` / `ruoyi-admin`。参考实现是 `backend/ruoyi-demo` 与 `frontend/src/views/demo/ticket`。
- 不引入任何原业务系统、其它企业的功能、字段、角色、SQL、客户数据、内部技能或私有网址；不恢复第三方登录或移动端 H5。
- 设计基线以 `doc/system-design/01–04` 为准。实现偏离先在对应 Task 记录原因并经确认；文档与代码冲突时不得默默按旧实现交付。

## 目录速查

| 关注点 | 位置 |
|---|---|
| 后端配置（环境变量占位） | `backend/ruoyi-admin/src/main/resources/application*.yml`、`logback.xml` |
| 示例工单后端（独立模块） | `backend/ruoyi-demo/src/main/java/com/ruoyi/demo` 与 `resources/mapper/demo` |
| SQL（基线 / Quartz / 增量） | `backend/sql/` |
| 皮肤单一来源 | `frontend/src/config/skins.ts`、`src/assets/styles/skin.scss`、`src/assets/logo`、`src/assets/images/skins` |
| 明暗与令牌 | `frontend/src/utils/theme.ts`、`src/store/modules/settings.ts`、`src/assets/styles/{radius,typography,status,loading}.scss` |
| 通用外壳 | `frontend/src/layout/components/{Navbar,Sidebar,HeaderNotice,SkinSettings,Copyright}` |
| 通用组件 | `MousseEmpty`、`MousseChangelog`、`MoussePageHeader`、`UserSelect`、`ExcelImportDialog`；加载指令 `directive/mousseLoading.ts` |
| 示例工单前端 | `frontend/src/api/demo/ticket.ts`、`src/types/api/demo/ticket.ts`、`src/views/demo/ticket/**` |
| 部署 | `deploy/docker-compose.yml`、`.env.example`、`config/application.yml`、两个 Dockerfile、`nginx.conf` |

## 工作流

1. **先读再改**：动接口或字段前读四份设计产物；动样式前查 `skins.ts` 与令牌，不要另起一套颜色或圆角常量。
2. **小步修改与验证**：后端仅受影响模块 `mvn -pl ruoyi-demo -am test`，最终 `mvn test`；前端 `npm run lint`、`npm run typecheck`、`npm run build:prod`；部署 `docker compose config`。验证证据必须来自实际执行，不编造通过项。
3. **版本一致**：`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts`、`frontend/package.json`、`backend/pom.xml` 同步。更新日志当前版本由 settings 判定，用户向说明放 `releaseNotes.ts`，工程记录放 `CHANGELOG.md`。
4. **提交**：任务完成并验证后再本地提交，中文提交信息，形如 `v0.1.0: TaskN 摘要`。未经明确授权不 push、不打 tag、不建 Release、不改远程仓库设置。不要重写或合并到 `main`。
5. **文档收口**：修改表结构同步 `01-data-dictionary.csv` 与幂等 SQL；改接口同步 `03-business-flow.md` 与前后端类型；改权限同步 `04-permission-matrix.csv`、菜单授权与按钮；改皮肤同步 `02-page-design.md` 与 `releaseNotes.ts`。

## 编码约定

- 后端 Java 17、`com.ruoyi` 基础包、构造注入或既有 `@Autowired` 风格均可，但新模块不要依赖隐式静态上下文做难测逻辑；业务错误优先返回有意义的业务码。Long 主键对前端一律字符串化。状态更新必须带原状态/归属条件并检查影响行数，状态变更与日志同一事务。
- 前端 Vue 3 `<script setup lang="ts">`、组合式 API、Pinia。新代码不使用 `any`；原生页面存量类型债务由 `typecheck-baseline.json` 棘轮管理，只允许调低。ESLint warning 上限见 `package.json`，同方向只降不升。
- CSS 令牌前缀 `--ms-`、类前缀 `ms-`。颜色优先 `--el-*` 与皮肤派生变量；风味皮肤规则只命中 `html[data-skin]:not([data-skin='default'])`。图标沿用 `src/assets/icons/svg` 原生功能图标，品牌美术必须原创矢量。
- 无障碍：图标按钮补 `aria-label`，弹窗加载时禁用重复提交，动效遵循 `prefers-reduced-motion`，表单错误内联显示并保留用户输入。

## 安全红线

- 不提交密钥、口令、Token、真实客户数据、生产配置或带口令的 `.env`；示例只能是占位值，真实值由部署环境注入。
- 不把私有工作稿、本地智能体缓存、`target/`、`node_modules/`、`dist/`、日志或上传内容提交进仓库。
- 对外发布、变更默认分支或修改 GitHub 模板/可见性设置必须由维护者单独确认后手动执行。
