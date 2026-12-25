# 慕斯开发指引

## 分支与版本

- `v0.1.0` 的开发位于 `mousse` 分支，与主分支没有共同历史；主分支保持原样，不合并、不推送由自动化完成。
- 版本号四处一致：`backend/pom.xml`（含父工程与各子模块）、`frontend/package.json`、`frontend/src/settings.ts`、`frontend/src/config/releaseNotes.ts`。发版前用 CI 的版本一致性步骤校验。

## 本地开发闭环

```bash
# 后端：只测示例模块及其依赖
cd backend && mvn -pl ruoyi-demo -am test
# 或全量后端测试/打包
mvn -B -ntp test
mvn -B -ntp -DskipTests package

# 前端
cd frontend && npm ci
npm run lint && npm run typecheck && npm run build:prod
```

后端使用 JDK 17+ 与 Maven 3.9+；前端 Node 22 口径。开发环境数据库与 Redis 启动方式见根 README。环境变量未设置时数据库默认 `localhost:3306/mousse`、Redis `localhost:6379`，`JWT_SECRET` 为空时只适合对照原生行为排查，不应照搬上线。

## 修改指引

### SQL 与字典

- 表结构改动先更新 `doc/system-design/01-data-dictionary.csv`，再同步 `backend/sql/*.sql`；原生 `sys_*` 表不要为模板新增业务列。
- 示例模块增量保持幂等：用 `CREATE TABLE IF NOT EXISTS`、按 `dict_type + dict_value` / `role_key` / 固定 `menu_id` 判重，角色授权通过查询 `role_key` 得到 `role_id`。不写示例账号和可用口令。
- 新增字典应给出 `list_class`（Element Tag 语义色）和是否默认；前端 `DictTag` 与 `useDict` 自动读取，无需手写选项。

### 后端模块

- 参考 `ruoyi-demo`：独立 `pom.xml`、包 `com.ruoyi.demo`、VO Long→字符串、DTO 校验、服务层显式范围、SQL 条件更新。模块依赖 `ruoyi-common` 与 `ruoyi-system`，不要反向依赖 `ruoyi-admin`。
- 业务异常用模块自有异常 + `@RestControllerAdvice(basePackages=...)`，未知异常继续交若依全局处理器，不把堆栈返回给前端。
- 写单测时 Mockito 静态 mock `SecurityUtils` 注入登录身份；新增 SQL 分支应同步更新测试策略里的 Mapper 审阅/集成清单。

### 前端页面与组件

- 新页面由菜单 `component` 动态加载，文件放 `frontend/src/views/<模块>/<页面>/index.vue`；静态路由只用于登录、注册、锁屏、错误页、个人中心与原生隐藏页。
- 通用列表：`MoussePageHeader` + 筛选带 + `Pagination` + `MousseEmpty`；状态列用 `DictTag`，动作遵循 `v-hasPermi` 与状态/归属双重判断。
- `request` 拦截器对 400/403/404/409 等业务码保留 `Error.message` 与 `code`，调用方按需刷新详情或聚焦表单；401 仍清会话回登录。
- `UserSelect` 远程候选由宿主 `fetchUsers` + `seed` 注入，不内置业务过滤；`ExcelImportDialog` 只负责通用上传/模板/更新选项。

### 品牌与皮肤

- 资产均为原创 SVG：应用标识 `assets/logo/logo.svg`、四枚风味徽记、八张亮暗皮肤艺术图、`login-mousse.svg`。新增时保持同母题亮暗成对，低对比、矢量、无外链。
- 主色由 `skins.ts` 定义，经 `handleThemeStyle` 计算 `light/dark` 与文本提亮/填充色令牌；不要在 scoped 样式中写死品牌主色。
- 加载动效 `MOUSSE_LOADING_SVG` 由 `mousseLoading` 注入 Element `v-loading`，动画在 `loading.scss`，reduced-motion 退化为静态加呼吸。

## 提交前检查

1. 受影响测试/门禁全部通过，记录真实输出，不编造。
2. `git status --short` 只包含预期源码与文档；`git diff --check` 无空白错误。
3. 版本/更新日志/设计文档与代码一致；没有新增密钥、真实数据、原业务标识、内部技能或被忽略目录。
4. 中文任务提交；不 push、不打 tag、不合并主分支。发布动作由维护者另行授权。
