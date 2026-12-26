---
name: local-dev-runbook
description: "Use when starting, restarting, verifying or stopping the current project's local development stack — 启动后端 / 启动前端 / 本地没有 MySQL 或 Redis / 端口被占用 / 重启后改动不生效 / 登录失败 / 修改后该跑哪些检查。"
---

# 本地开发运行手册 —— 启、验、停

本技能补充根 README 的快速开始，强调顺序、前置检查与常见坑。所有口令通过环境变量或未入库的本地 `.env` 提供，不在命令、文档或提交里写真实值。路径按仓库根解析；顶层是 `backend/` 与 `frontend/`，不要使用原若依的旧目录名。

## 前置与端口

| 组件 | 典型地址 | 探测 |
|---|---|---|
| MySQL 8 | `localhost:3306`，库 `mousse` | `mysqladmin ping` 或按 README 用客户端查库 |
| Redis | `localhost:6379` | `redis-cli ping` 返回 PONG；有口令时带认证 |
| 后端 Spring Boot | `localhost:8080` | `GET /captchaImage` 返回 HTTP 200 与 JSON |
| 前端 Vite | `http://localhost:80`（以实际启动输出为准） | 浏览器打开登录页 |
| Compose 前端 Nginx | `http://localhost:8088`（`HTTP_PORT` 可调） | `docker compose ps` 四服务健康后访问 |

工具：JDK 17+、Maven 3.9+、Node 22 与 npm、MySQL 8、Redis 6+、Python 3 仅运行 `e2e/` 静态脚本时需要，Docker 仅 Compose 部署或可选真实数据库集成时需要。Windows 可用 PowerShell 环境变量，Git Bash/macOS/Linux 用 export。

## 1. 先准备数据库与 Redis

- 数据库需按顺序执行 `backend/sql/ry_20260417.sql`、`quartz.sql`、`mousse_v0.1.0.sql`；可重复执行增量验证幂等，详见 `doc/system-develop/local-rebuild.md`。初始化会改库结构，先确认目标库，禁止对未确认的库执行删除。
- 示例增量预置 `B0002` 示例申请人、`B0003` 示例处理人、`B0004` 示例主管并分别绑定 `demo_requester` / `demo_handler` / `demo_manager`，可直接登录跑通流程；`B0001` 慕斯为管理员；新增用户工号留空由服务端从 `B0005` 起顺序分配。勿把个人口令写进文档或测试脚本。
- 若 MySQL/Redis 未运行：本地服务由开发者按自己的环境启动，或使用 `deploy/` 的 Compose 从源码起全套。不要擅自停止不是本次启动的进程。

## 2. 后端构建、启动与重启

```bash
cd backend
mvn -B -ntp -pl ruoyi-demo -am test          # 只改示例模块时的秒级反馈
mvn -B -ntp -DskipTests package              # 产出 ruoyi-admin/target/ruoyi-admin.jar
java -jar ruoyi-admin/target/ruoyi-admin.jar
```

必须设置 `JWT_SECRET`（足够长的随机串）及与实际环境一致的 `DB_URL` / `DB_USERNAME` / `DB_PASSWORD` / `REDIS_*`；上传与日志目录由 `MOUSSE_UPLOAD_PATH`、`LOG_PATH` 指定，本地应指向自己有写权限的目录。后端启动以日志出现启动完成并访问 `/captchaImage` 成功为准，不以命令已执行为准。

- 改了 Java/MyBatis XML 后需重新打包并重启后端。Windows 若打包报无法重命名 jar，通常是旧实例锁定文件：只停本次启动的 `java -jar ...ruoyi-admin.jar`，确认后再打包重启，不按镜像名或端口误杀其他服务。
- 若端口被占用，先识别命令行：是自己的旧后端则停掉重启；不是则换 `SERVER_PORT` 并同步前端代理，不盲目结束未知进程。
- 改字典/菜单/角色后，已登录管理员可能持有旧缓存；重新登录后再判断权限是否生效。

## 3. 前端开发

```bash
cd frontend
npm ci
npm run dev
```

Vite 代理目标见 `vite.config.ts`，默认指向本地后端；后端换端口时同步修改。仅改前端通常无需重启后端；Vite 未热更时先看终端是否编译报错，不要先怀疑缓存。

## 4. 改动后的最小验证

| 改动 | 先跑 |
|---|---|
| 后端 Service/Policy/Controller | `mvn -B -ntp -pl ruoyi-demo -am test` |
| SQL / 权限 / 数据范围 | 受影响单测 + `python e2e/run.py static` + 在本地专用库核对行数与幂等 |
| 任意 `.vue` 或前端 TS | `cd frontend && npm run lint && npm run typecheck`；改模板再 `node e2e/vue_sfc_check.cjs` |
| 主题/皮肤/加载/组件 | 上述前端检查 + 浏览器看亮暗、风味、窄窗口、减少动效 |
| 部署 | `docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet`，有 Docker 时再实跑 |
| 准备提交 | `python e2e/run.py static`、`git diff --check`、检查 `git status` |

前端 ESLint warning 与 vue-tsc 错误数均为棘轮：只许调低基线，不为通过调高。类型检查通过阈值不等于零错误，汇报须写清实测数量。完整后端测试、构建与真实验收在版本冻结后做一次，详见 `testing-strategy.md`。

## 5. 浏览器与真实验收排障

- 登录先排除验证码：开发配置可影响验证码开关，不能把临时测试环境设置带入生产；登录失败先确认工号状态、角色授权与是否需重新登录刷新权限。
- 五皮肤检查顺序：跟随系统/浅/深三态各切一次；原味不铺底、风味皮肤有背景与侧栏玻璃；刷新与重新登录后保持本机选择；窄窗口无横向整页溢出；减少动效时不播放长动画。
- 示例工单重点看：不同角色列表范围、按钮是否显示、直调接口是否仍被后端拒绝、两位处理人同时受理时败者是否刷新、终态是否没有动作、驳回空白原因是否内联提示。
- 公告点击已读与全部已读是否幂等；操作日志字段符合原生定义；缓存/监控页可正常打开，网络面板无失效请求。

## 6. 停止与清理边界

- 只停止本次启动的后端、Vite、临时数据库或 Redis，先核对进程命令行和目录。不要批量清理未知 `java`/`node` 进程。
- `docker compose down -v` 会删除数据库卷，属于不可逆操作；只在确认是本地一次性验证环境并取得授权后执行。
- 临时日志、上传、截图、测试库与 `.env` 不入库；结束验收后记录证据与未完成边界再提交文档。
