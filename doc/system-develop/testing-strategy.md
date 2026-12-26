# 测试策略（单测 / 静态契约 / 本地 E2E / 验收 / 测试报告）

> 目标不是把“测过”写得好听，而是让每类风险都有最低成本、可重复执行的证据。工具命令按当前 `backend/`、`frontend/`、`e2e/` 真实入口维护；版本冻结后按本文件执行并写报告。

## 1. 测试分层与触发时机

| 层级 | 前置 | 入口 | 运行时机 | 负责的风险 |
|---|---|---|---|---|
| 后端单元测试 | JDK 17+、Maven | `cd backend && mvn -B -ntp -pl ruoyi-common,ruoyi-system,ruoyi-demo -am test`（全量 `mvn -B -ntp test`） | 改后端即跑；CI 全量 | 排序白名单/方向/拼音 collation、人员展示回退、默认 B 系列工号格式/解析、原生用户新增的自动取号/跳过占用/显式推进/序列失败拒绝、策略归属、状态机分支、Service 校验/异常/事务边界、CAS mock 路径、编号重试 |
| 前端静态门禁 | Node 22、`npm ci` | `cd frontend && npm run lint && npm run typecheck` | 改前端即跑；CI | ESLint 告警棘轮、vue-tsc 错误棘轮、新增/重写文件零错误 |
| Vue SFC 结构点检 | 前端依赖已安装 | `node e2e/vue_sfc_check.cjs [file...]` | 改 `.vue` 后；CI `static` | 缺结束标签、裸 `<template>`、HTML 注释提前闭合等构建期/渲染期错误 |
| 仓库静态契约 | Python 3、Node 仅 SFC 需要 | `python e2e/run.py static` | 提交前自检；CI `repo-gate` | 版本四源、模板状态、SQL 幂等/数据边界/内置 B0001 与 B0002–B0004 人员种子/序列推进、Controller/SQL/矩阵/前端权限对账、皮肤与挂载点、全站时间/人员列排序接入与白名单、工号口径 |
| 真实 HTTP 本地 E2E | 专用测试库 + Redis + 已启动后端 + 测试工号 + 临时关闭验证码 | `python e2e/run.py local -v`（`--only native_baseline_lifecycle` / `demo_ticket_lifecycle` 可单跑） | CI `local-e2e` 每次用全新 MySQL 8 / Redis 7 自动运行；本地改 Mapper/权限/状态机/原生定制后复跑 | 真实 Mapper SQL：默认工号顺序分配与显式推进、科室子树/角色叠加、拼音与工号排序；工单数据范围、CAS 影响行数、时间线事务、字符串 ID、并发败者行为、HTTP 业务码 |
| 数据库初始化实跑 | MySQL 8 客户端、专用空库 | 顺序执行三份 SQL，增量再执行一次并查询行数 | 改 SQL/基线后、冻结验收 | 基线可导入、增量首次/重跑幂等、字典/角色/授权数量无重复、无示例工号 |
| Compose 配置 | Docker CLI/Compose 插件 | `docker compose -f deploy/docker-compose.yml --env-file deploy/.env.example config --quiet` | 改部署即跑；CI | 插值、服务依赖、卷、网络、挂载路径有效 |
| 容器与浏览器人工验收 | Docker daemon / 真实浏览器 | 按 `deployment.md`、`regression-checklist.md` | 人工复核、全面审查及系统部署验证阶段；环境不具备或未实跑则如实记未执行 | 四容器构建/健康/登录/Nginx 安全头/附件限制、五皮肤明暗、公告、锁屏、窄窗口、无障碍 |
| 独立代码评审 | 用户明确触发 | `.agents/skills/leader-code-review` | 版本审查时一次性使用 | 权限/并发/契约/死代码/文档偏差；报告用完删除 |

单测秒级可本地常跑；静态契约不进服务，是提交前默认门禁；真库、浏览器、容器证据不能用单测或 `compose config` 冒充。

## 2. 当前质量水位与自动化边界

> 这里是自动化水位的唯一汇总处；版本收口或门禁调整时同步实测值。数字下降或持平才正常，棘轮只降不升。

| 项 | 当前水位 | 守护 / 复跑入口 | 规则与未自动化边界 |
|---|---|---|---|
| 后端单测 | 40 项：`ruoyi-common` 9、`ruoyi-system` 6、`ruoyi-demo` 25 | `cd backend && mvn -B -ntp test`，CI `backend` | 改受影响范围必过；修 bug 补回归断言；新增原生定制带服务层回归。mock 不能证明真实 SQL/锁行为 |
| 后端打包与覆盖率 | `clean package` 含测试并产出 `ruoyi-admin/target/ruoyi-admin.jar`；JaCoCo 只汇总不设阈值 | CI `backend` | 产物不入库；先统计再决定是否收紧，不用低覆盖模块平均掩盖业务 |
| ESLint | 0 error / 247 warning，允许上限 252 | `frontend/package.json` 的 `--max-warnings`，`npm run lint` | 只降不升；新增/重写文件 0 error、不新增 warning；剩余多为原生页面既有告警 |
| vue-tsc | 存量 169 条，基线 169（曾由 173 调低 4 条） | `frontend/typecheck-baseline.json`，`npm run typecheck` | 新写/重写文件 0 error；修旧只降基线；Vite 构建不替代类型检查 |
| 静态契约 | 5 项 | `python e2e/run.py static -v`，CI `repo-gate` | 版本四源、SQL、权限、前端设计/排序/人员、Vue SFC；新增重复约定优先升级为脚本 |
| 文档与钩子 | 版本标注、CSV 列一致性、钩子自测 | `check_version_annotations.py`、`check_doc_tables.py`、`test_check_version_annotations.py` | 活文档只写当前口径；误报需写清豁免，卫生扫描只扫受跟踪文本 |
| 真实服务 HTTP | 2 个场景、47 项断言：原生基线 28 + 示例工单 19 | CI `local-e2e`；本地 `python e2e/run.py local -v` | 一次性 MySQL 8 / Redis 7；覆盖工号/筛选/拼音排序与工单范围、CAS、日志；尚未拆成 JUnit Testcontainers，新增 Mapper 分支必须登记场景 |
| 模板自测与生成物构建 | 快速自测 + `--with-build` 真实 Maven/npm 构建；具体通过项数见对应版本测试报告 | `python .agents/hooks/check_template.py . --with-build`，CI `template-selftest` | 两阶段、品牌/模板残留、分支/发布/部署口径、生成物可构建；已收尾项目删除该钩子后自动跳过 |
| Compose 编排 | `config --quiet` 通过 | CI `frontend` 与本地同命令 | 只证明渲染有效；**四容器真实构建/健康/升级持久化尚未由模板仓库实跑证明**，须在可用 Docker 环境按部署/回归清单实测并写入报告 |
| 浏览器端到端 | 人工复核为主，尚无 Playwright/Cypress 自动化 | 人工按 `regression-checklist.md`，CI 不运行浏览器 | 五皮肤/明暗、空态/错误态、关键弹窗、键盘、窄窗与减少动效需要真实浏览器证据；不因静态构建绿色而写成视觉通过 |

## 3. 后端单测口径

- `backend/ruoyi-common/src/test/java/com/ruoyi/common/utils`：`EmployeeIdUtilsTest`（3）覆盖 `B0001`/`B0002`/`B0005`、四位补零与超过 9999 扩展、仅解析规范 `Bnnnn` 推进行与非法序号；`MousseSortUtilsTest`（3）覆盖时间/人员白名单升降序、默认方向、拼音 collation 与恶意列/方向被拒；`PersonNameUtilsTest`（3）覆盖昵称+工号直接拼接、trim、缺项回退、相同去重与空值。`ruoyi-common` 共 9 项。
- `backend/ruoyi-system/src/test/java/com/ruoyi/system/service/impl/SysUserServiceImplEmployeeIdTest`（6）覆盖原生用户新增：空/空白工号取下一序号、跳过已有或逻辑删除占用的工号、显式 `Bnnnn` trim 后保存并推进序列、自定义非默认格式不消耗序列、序列未初始化或推进失败在写入前拒绝。真实行锁与并发仍由 `native_baseline_lifecycle.py` 在 MySQL 上验证。
- `ruoyi-demo` 25 项；全模块合计 9 + 6 + 25 = 40 项。
- 位置 `backend/ruoyi-demo/src/test/java/com/ruoyi/demo`：`DemoTicketPolicyTest`（5）覆盖范围优先级、查看、编辑、取消、完成与终态；`DemoTicketServiceImplTest`（20）覆盖提交编号/重试/TTL、字典、归属、状态冲突无日志、受理写受理人、完成权限、管理员代办、详情正文/时间线、列表归一化与空范围。
- Mockito mock mapper、字典、Redis；`mockStatic(SecurityUtils.class)` 注入登录身份。断言业务异常 `code` 与消息，不只断言抛异常；验证冲突时 `update` 不执行或影响 0 行时不 insert 日志。
- 纯规则留 Policy；Controller 薄、Service 事务边界清晰。新写 SQL 分支（数据范围、CAS、筛选）若不能由单测真实覆盖，必须在测试报告列“待真库验证”并配 E2E/人工证据，不宣称 mock 已证明 SQL 正确。
- CI 运行全部模块测试并打包 jar；JaCoCo 覆盖率只作基线统计，不设虚高阈值。`*IT` 或需 Docker 的集成测试不混入秒级单测，接入独立 profile 后单列。

## 4. 前端与静态契约口径

- ESLint：`npm run lint` 必须 0 error；warning 不超过 `package.json` 的 `--max-warnings`（当前实测棘轮）。vue-tsc：`npm run typecheck` 错误数不得超过 `frontend/typecheck-baseline.json`，修掉旧错误同步调低，不调高；新增与重写慕斯文件 0 error。构建 `npm run build:prod` 仅由 Vite 转译，不替代类型检查。
- 静态契约纯标准库 Python（SFC 点检需前端 node_modules 的 Vue 编译器）。所有脚本按 `__file__` 定位仓库根，不依赖 cwd；输出中文可读定位；每项登记在 `e2e/run.py` 唯一清单。
- 当前 Mousse 基线契约：`version_contract`、`sql_contract`、`permission_contract`、`frontend_contract`、`vue_sfc_check`。后续新增状态/权限/主题/排序规则优先补相应脚本，不靠评审记忆。`frontend_contract` 扫描全部页面可见列：凡表头含时间、日期或人员语义必须 `sortable="custom"`，可排序表必须绑定 `@sort-change`、复用排序入口或本地全集排序并正确重置；同时对账各 Controller 白名单键、人员列拼音 collation、`PersonNameUtils` 与更新说明/指南的最终口径。新业务列表接入后自动受同一扫描约束。`sql_contract` 校验模板基线为工号 `admin`、昵称「慕斯」且无旧工号种子；初始化后的项目按新身份核对基线卫生。
- 模板初始化后由 `init_project.py` 改名 SQL/组件/加载器/背景路径；契约按改名后的实际约定定位，不写死某一品牌目录。`permission_contract.py` 优先读取 `doc/system-design/04-permission-matrix.csv`，初始化后的待办骨架尚无示例权限时回退到 `doc/examples/demo-ticket/04-permission-matrix.csv`。
- `check_template.py` 在临时副本实际跑两阶段：品牌替换后断言新身份与钩子；收尾前验证 `--summary/--tagline` 预检零写入，收尾后断言项目文档/界面文案/骨架生成、参考归档、模板入口与 CI 模板任务清零、独立残留复扫为零、钩子与四项 Python 契约通过、重复收尾被拒绝。`--with-build` 还会在收尾后的临时新项目里真实执行 `mvn -B -ntp package`（含剩余模块测试）、`npm ci`、`npm run lint`、`npm run typecheck`、`npm run build:prod` 并断言可运行 jar 与 `dist/index.html`；CI `template-selftest` 始终带该参数，本地可按需运行。模板源 CI 的 `repo-gate` 还会对真实仓库跑完整 `e2e/run.py static`（含 Vue SFC）。

## 5. 本地 E2E 场景与数据规范

- 入口与场景见 `e2e/README.md`。`native_baseline_lifecycle.py` 使用真实 HTTP 与一次性专用实例，验证列表 `employeeId` 字段、角色筛选、昵称拼音与工号排序、白名单忽略恶意列、自动工号 B0005/B0006、显式 B0042 推进到 B0043、重复与清空拒绝、科室子树/角色叠加及空集（收口实测 28 项断言）。`demo_ticket_lifecycle.py` 覆盖工单主链、编辑/类型不可改、管理员不越权编辑、驳回/取消/完成终态、空白/超长/非法字典/过去日期、双线程并发受理、管理员自办与代办、跨范围 403、缺失 404、非法 ID 400（收口实测 19 项断言）。
- 专用测试库一次性初始化并内置四名合成人员后，原生场景由管理员通过 HTTP 自行创建带 `E2E基线-<时间戳>` 前缀的两级部门与测试用户并绑定角色；脚本只从环境变量读工号与口令，不落库、不打印 token/口令。需要关闭验证码的测试配置只限可丢弃本机实例或 CI 一次性服务容器，不能写入生产配置或长期共享环境。
- 脚本创建的数据必须带可识别前缀（`E2E<场景>-<时间戳>`），不依赖固定自增 ID，不用保留编号段；脚本不连接数据库、不包含自动删库脚本，允许保留在专用库供复核，重新建库即由维护者丢弃。若未来加清理动作，必须先核对范围并取得授权。
- 并发断言接受真实业务竞态的合法结果：一个成功，败者因权限/范围或状态返回 403/409；只断言最终一致性与仅一条 accept 日志，不硬编码赢家。
- 新增业务 Mapper 条件、数据范围、权限或状态迁移时，先在同一业务模块补场景并登记 `LOCAL_SUITE`，让 CI `local-e2e` 自动运行；后续可补优先级：真库 SQL 幂等/重复授权计数、Mapper 参数对账、公告已读幂等、登录/权限缓存失效。每个新场景同时更新 `e2e/README.md` 与回归清单，不在临时终端里跑完就算完成。

## 6. 人工复核与验收门禁

- **人工复核是开发工作流的独立阶段**：Task 实现与受影响自测完成后停下交付复核；用户按实施者给出的运行/访问方式、测试工号准备、操作路径与预期结果真实操作。复核反馈修复后重跑受影响检查并再次请用户复验；未获明确确认不得进入后续全面审查、系统部署、归档或发布。
- 复核交付说明至少包含：可体验范围、环境与版本、工号角色准备方式（真实口令不入库）、逐项操作路径、已知限制与未覆盖项。测试报告记录复核日期、范围、结论；未完成时写“待用户确认”，不提前填写通过。
- 按 `doc/system-develop/regression-checklist.md` 逐项执行，覆盖环境与数据库初始化、认证/会话、三种示例角色权限矩阵、工单状态机/并发/日志/分页筛选、原生系统管理、公告与首页、五皮肤×明暗与经典、加载/空态/错误态、窄窗口与键盘、Docker/Nginx 附件限制。
- 浏览器验收必须使用真实构建或开发页面并截图/记录环境；没有图形环境或只抽查部分页面时写明未执行/未覆盖范围，不把静态构建通过写成视觉通过。
- 容器验收记录 `docker compose ps` 健康状态、首次初始化日志、`/captchaImage` 与前端首页、登录后主流程、`/prod-api/profile/` 非头像返回 403、backend 未直接对外暴露。仅 `config` 通过只证明编排可渲染。
- 人工复核明确确认功能无误后，才进入全面审查并在最终代码上做全量检查；全面审查通过后紧接系统部署（已确认目标实际部署并验证，否则如实记录未部署），部署阶段结束后才归档与发布。自动测试、lint、类型检查、构建、代码评审均不能代替用户验收。

## 7. 测试报告模板（`doc/vX.Y.Z-test-report.md`，归档移入 `doc/history-version/test-report/`）

```markdown
# 慕斯 vX.Y.Z 测试报告
## 1. 元信息
- 测试日期 / 提交 HEAD / 分支 / 模板或初始化项目 / 验证环境（OS、JDK、Maven、Node、npm、MySQL、Redis、Docker）
## 2. 执行结果总览
| 检查 | 命令 | 实测结果 | 证据位置/说明 |
## 3. 后端单测与构建
- 模块数、测试数、失败/错误/跳过、耗时、jar 大小、覆盖率（只统计则注明无阈值）
## 4. 前端与静态契约
- lint error/warning 与上限、typecheck 错误数与基线、build 产物文件数/大小、`run.py static` 各脚本结果、模板自测通过项
## 5. 真库与本地 E2E
- SQL 首次/重跑、表/字典/权限计数、E2E 场景断言数、未跑项及原因
## 6. 人工复核、浏览器与容器验收
- 人工复核日期/范围/操作路径/结论/未关闭反馈；逐项浏览器结果与截图索引；容器四服务健康/登录/代理实测；不可用环境写未执行，不推测
## 7. 缺陷与修复复验
- 现象、根因、修复文件、回归断言、复测结果；确认不是产品缺陷的误报也说明依据
## 8. 文档同口径
- 四件套/权限/版本/用户说明/CHANGELOG/模板清单核对
## 9. 未覆盖边界与遗留问题
- 逐项写未执行的检查、已知限制、责任范围、处置方式或延后原因；分阶段记录结论（人工复核、全面审查、系统部署验证、版本发布），系统部署明确写实际部署结果或“未部署”及原因
```

## 8. 冻结与缺陷闭环

1. 开发期只跑受影响测试；修 bug 先补能复现的回归断言并确认红灯，再改代码见绿灯；跨公共契约改动才扩展直接使用方。
2. 任务与受影响自测完成后进入人工复核；反馈修复并复验，获用户明确确认后才进入全面审查并在最终代码上跑一次完整检查；全面审查通过后紧接系统部署，之后才归档与发布。若审查后仍改产品代码/测试，重新跑受影响测试与完整检查，最终计数只在冻结后写一次；若改变用户可见行为，重新进入人工复核。
3. 系统部署阶段把实际命令、目标环境、验证证据或未部署结论写入测试报告；版本归档阶段收口文档只改文档时跑文档钩子与静态契约，不重跑产品全套；若发现必须改代码或测试，回到上一步并重新确认部署状态。
4. 报告区分“通过”“失败已修”“未执行/环境不具备”“人工复核待确认/已通过”“后续排期”；禁止把未执行或未获用户确认写成通过，也不把已知缺陷藏到脚注。
