# 慕斯测试策略

## 目标

用与模板体量相称的成本保护三类风险：**原生能力不被业务清洗误伤**、**示例工单的权限/状态边界正确**、**开源仓库可干净安装、构建与部署**。不照搬具体业务系统的契约测试。

## 分层

| 层级 | 范围 | 工具与位置 | 触发 |
|---|---|---|---|
| 后端单元测试 | `DemoTicketPolicy` 角色/可见范围/编辑/取消/完成与终态；`DemoTicketServiceImpl` 提交编号与重试、字典校验、403/404/409、受理写受理人、归属、无日志冲突 | JUnit 5 + Mockito，`backend/ruoyi-demo/src/test/java` | 每次变更，CI |
| 后端构建 | 六模块 Reactor 编译、打包与依赖解析 | `mvn -B -ntp test` / `mvn -B -ntp -DskipTests package` | CI、冻结验收 |
| MySQL SQL 冒烟 | 干净 MySQL 8 顺序执行基线、Quartz、增量两次；核对 33 张表、四组字典 4/4/5/5、三角色授权 4/5/6、无重复、`sys_notice_read` 唯一键 `(notice_id,user_id)` 与默认时间 | `mysql` 客户端；脚本 `backend/sql/*.sql` | 修改 SQL 或冻结验收（手工/环境具备时） |
| Mapper 集成 | 动态条件、模糊/半开日期筛选、角色数据范围 SQL、CAS 影响行数、时间线排序 | 真实 MySQL 8；尚无自动化 Testcontainers 套件 | 发布前手工或后续补齐 |
| 前端静态门禁 | ESLint、`vue-tsc --noEmit`（棘轮）、Vite 生产构建 | `frontend/package.json`、`scripts/typecheck-baseline.mjs`、`typecheck-baseline.json` | 每次变更，CI |
| 部署配置 | Compose 插值、服务依赖、卷与环境变量渲染 | `cd deploy && docker compose --env-file .env.example config` | 修改部署，CI |
| 端到端手工回归 | 登录/退出/验证码、五皮肤×明暗、公告已读、锁屏、工单三角色矩阵与双开冲突、原生 CRUD 冒烟 | 浏览器，真实 MySQL + Redis + 后端 + 前端 | 版本冻结 |

## 后端自动化用例清单（v0.1.0）

- `DemoTicketPolicyTest`（5）：范围优先级；`canView`；编辑仅本人；取消本人/管理员；完成受理人/管理员与终态拒绝。
- `DemoTicketServiceImplTest`（20）：提交生成 `pending` 与 `submit` 日志、Redis `INCR` 首次 48h 过期、编号重复重试一次不重复续期、非法字典 400、非法状态 409 且不更新不写日志、管理员对他人待受理编辑 403、未改历史期望日期保留且编辑不写日志、改到过去日期 400、驳回空白原因 400、驳回去空白写日志、受理写受理人与 `accept` 日志、受理人完成、非受理人完成 403、管理员代办不改 `handler_id`、管理员取消他人待受理、范围外详情 403 不读正文、不存在 404、范围内详情返回全文与日志、CAS 影响 0 行 409 不写日志、列表角色范围优先级与筛选归一化、日期倒置 400 与无范围角色空集。

## 前端门禁口径

- `npm run lint`：0 error；warning 总数不得超过 `package.json` 中 `--max-warnings`（当前实测基线）。
- `npm run typecheck`：`vue-tsc --noEmit` 错误数不得超过 `typecheck-baseline.json`；修掉旧错误时调低基线，禁止为通过而调高。新写与重写文件必须 0 error。
- `npm run build:prod`：必须成功，`dist/` 不入库。构建输出包含 gzip 时只校验产物生成，不提交压缩文件。

## 手工回归重点

1. 干净环境初始化 SQL → 用 `admin` 登录 → 首次安全提醒/个人中心修改密码。
2. 五套皮肤（原味、香草奶油、抹茶、莓果、海盐）× 自动/浅/深，检查登录、首页、列表、空态、锁屏；默认皮肤不铺底。
3. 公告：点击即已读、全部已读幂等、公告管理查看已读用户、删除公告无孤儿记录。
4. 示例工单：三种示例角色按钮/接口/数据范围逐项对照权限矩阵；终态无可用动作；双开同时受理仅一人成功；驳回空原因、超长标题/描述/备注、过去日期、非法字典值均拒绝且保留输入。
5. 原生页面：用户/角色/菜单/部门/字典/公告至少一次查询与新增修改删除冒烟；操作日志不再出现业务编号列；部门无缩写字段。
6. 安全检查：没有 `.env` 入库、没有真实密钥或客户信息、受保护附件直链不能经 Nginx 下载、头像可正常显示。

## 已知缺口

- 未引入 Testcontainers：Mapper XML 的数据范围、半开日期与条件更新依赖真实 MySQL 的集成验证，当前以 XML 审阅、SQL 语法实跑与策略/服务单测组合覆盖。
- 前端尚无 Playwright/Cypress 端到端自动套件；手工回归清单是发布前必做项。
- 若运行环境没有可用 Docker 守护进程，只能执行 `docker compose config`，四容器实跑需要另行补证。
