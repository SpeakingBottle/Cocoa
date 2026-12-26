# e2e/ —— 慕斯工程门禁与端到端回归资产

这里不是一次性临时脚本堆放处，而是模板治理的一部分：纯源码静态契约进入 CI，需要真实服务的场景由本地/验收环境运行并留下证据。慕斯初始化出的新项目保留同一套入口与分层，脚本中的示例模块检查随示例去留调整。

## 分层与入口

```bash
python e2e/run.py static --list                 # 列出静态契约（改代码/提交前先看）
python e2e/run.py static                        # 全量静态契约，纯源码扫描，不连服务
python e2e/run.py static --only permission_contract -v
python e2e/run.py local --list                  # 列真实服务场景与前置
# 配置好专用测试实例与账号环境变量后：
python e2e/run.py local --only demo_ticket_lifecycle -v
```

退出码：0 全部通过；1 有失败、超时或前置不满足；2 用法错误。失败时完整输出在末尾回放，不闷掉。

### static 层（每次改动 / CI `repo-gate`）

| 脚本 | 守什么 |
|---|---|
| `version_contract.py` | 后端父 POM、前端 package、settings、releaseNotes 四处版本一致；CHANGELOG 使用中文标题并有未发布/当前版本节。只守当前项目自身口径，模板源状态由 `check_template.py` 校验 |
| `sql_contract.py` | 基线卫生与无普通角色、`B0001` 慕斯与工号唯一约束/序列表、示例增量仅一份；幂等表/字典/菜单关键字；只允许给 `B0002`–`B0004` 内置人员复用基线公开占位散列，禁止其他散列/口令明文、组织表写入与 DROP/DELETE；四字典三角色八权限九菜单 ID |
| `permission_contract.py` | Controller 8 个 `@PreAuthorize`、SQL 菜单权限、权限矩阵、前端引用四方对账；已删除 common 普通角色，角色列仅 admin + 三个示例角色。矩阵优先读 `doc/system-design/04-permission-matrix.csv`，初始化后该骨架尚无示例权限时回退到 `doc/examples/demo-ticket/04-permission-matrix.csv` |
| `frontend_contract.py` | 五皮肤键/主色/亮暗 SVG、徽记与登录背景、非默认皮肤选择器、加载 SVG 导出与 v-loading 注册、组件解析、登录页公开配置边界与用户说明挂载点；列表与空态回归（示例工单报头动作/无工具栏与刷新列表/公共筛选与原生表格、`MousseEmpty` 叠放卡片且全站不散落原生 `el-empty`）；用户管理科室/角色筛选、列表与导出共用 `buildListParams()`、初始密码兼容 `msg`、`SysUserMapper.selectUserList` 的 `EXISTS` 角色过滤位于数据范围之前；B 系列默认工号格式/事务分配/表单留空提示与人员合并展示回归守护 |
| `vue_sfc_check.cjs` | 借 `frontend/node_modules` 的 Vue 官方 `compiler-sfc` 编译模板，拦截缺结束标签、裸 `<template>`、注释提前闭合。先 `cd frontend && npm ci`；`--self-test` 验证检查有效 |

静态契约不需要后端、MySQL、Redis；但 `vue_sfc_check.cjs` 需要本地已装前端依赖，CI 负责安装。新增契约统一登记到 `run.py` 的 `STATIC_SUITE`，不要另起第二份清单。

### local 层（冻结验收 / 真实服务回归）

`demo_ticket_lifecycle.py` 用标准库 HTTP 驱动真实后端，验证：

- 申请人提交、处理人受理并完成；字符串工单 ID/日志 ID、列表不含 description、正文换行与时间线顺序；
- 编辑仅申请人本人待受理且不写日志；管理员对非本人工单编辑仍 403；
- 驳回空白原因 400、驳回原因 trim、取消与终态重复动作 409、各角色越权 403；
- 空白/超长标题、非法字典、过去日期 400；
- 处理人与管理员两个线程同时受理同一待受理单，恰一个成功，败者 403/409，时间线仅一条 accept；
- 管理员自建可编辑、处理人受理后管理员可代办完成；跨范围详情 403、不存在 404、非法 ID 400。

**仅对专用测试实例运行**，脚本不连接/清理数据库，不做生产兼容。准备：

1. 用一个可丢弃的专用库按 README 初始化三份 SQL；不要对共享库或生产库执行。测试实例临时关闭验证码，仅限本机或隔离网络，不把测试开关带入交付配置。
2. 通过管理后台建四个测试账号：一个申请人、一个处理人、一个主管、一个管理员；后三个角色按 `doc/system-design/04-permission-matrix.csv` 绑定，只使用本专用实例创建的测试账号。
3. 环境变量（只存在当前 shell 或本机私有环境，不入库）：

```bash
export E2E_BASE=http://127.0.0.1:18080
export E2E_CAPTCHA_DISABLED=1
export E2E_REQUESTER_USERNAME=... E2E_REQUESTER_PASSWORD=...
export E2E_HANDLER_USERNAME=...   E2E_HANDLER_PASSWORD=...
export E2E_MANAGER_USERNAME=...   E2E_MANAGER_PASSWORD=...
export E2E_ADMIN_USERNAME=mousse E2E_ADMIN_PASSWORD=...
python e2e/run.py local --only demo_ticket_lifecycle -v
```

脚本每次创建带 `E2E自动化-<时间戳>` 前缀的 6 张工单并保留在专用测试库供复核，不写清理 SQL；重新初始化专用库或丢弃该测试库即可。不要把口令或带账号的环境文件提交到仓库。

## 尚未自动化的边界

- 浏览器视觉与真实交互（五皮肤×亮暗、登录/首页/公告/锁屏、窄窗口、减少动效、表单键盘可达性）仍需人工回归，按 `doc/system-develop/regression-checklist.md` 执行并截图留证；本仓库未引入 Playwright/Cypress。
- 真实 MySQL 的 Mapper 条件/索引测试需专用库，由验收阶段脚本或后续 Testcontainers 集成任务补齐；`DemoTicketPolicy/ServiceImpl` 的 Mockito 单测不代替 SQL 执行证据。
- 四容器 Compose 实跑与 Nginx 附件限制验收需要可用 Docker 守护进程，见 `doc/system-develop/deployment.md` 与 `go-live-checklist.md`。
- 模板两阶段初始化自测不在本入口重复：由 `.agents/hooks/check_template.py` 与 CI `template-selftest` 负责；新项目由 `project-init/scripts/finalize_project.py --apply` 收尾后不再保留模板自测，其 `e2e/README.md` 由收尾资产改写为项目版本。
