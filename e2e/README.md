# e2e/ —— 慕斯工程门禁与端到端回归资产

这里不是一次性临时脚本堆放处，而是项目治理的一部分：纯源码静态契约与真实服务回归都进入 CI，本地/验收环境可复跑同一入口。慕斯初始化出的新项目保留同一套入口与分层，脚本中的示例模块检查随示例去留调整。

## 分层与入口

```bash
python e2e/run.py static --list                 # 列出静态契约（改代码/提交前先看）
python e2e/run.py static                        # 全量静态契约，纯源码扫描，不连服务
python e2e/run.py static --only permission_contract -v
python e2e/run.py local --list                  # 列真实服务场景与前置
# 配置好专用测试实例与账号环境变量后：
python e2e/run.py local -v                      # 运行全部已登记的真实 HTTP 场景
python e2e/run.py local --only native_baseline_lifecycle -v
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

### local 层（CI `local-e2e` / 冻结验收 / 真实服务回归）

`native_baseline_lifecycle.py` 用标准库 HTTP 驱动真实后端与 MySQL，验证模板对原生后台的定制没有退化为只靠 Mock：

- 新库四名内置人员的 `employeeId` 输出且不再出现旧 `userName`；按角色筛选示例申请人/处理人/主管/管理员分别只命中对应人员；
- 昵称按姓名拼音升序/降序；工号升序/降序；非白名单排序列被忽略且不影响后续查询；
- 通过真实新增部门与用户，验证一级部门包含下属科室、二级科室只含直属用户、科室子树与角色叠加只保留同时满足者、无匹配返回空集；
- 新增用户不填工号依次得到 `B0005`、`B0006`；显式 `B0042` 经 trim 保存并把后续自动工号推进到 `B0043`；重复显式工号被拒；编辑清空既有工号被拒且原值不变。

`demo_ticket_lifecycle.py` 验证示例工单的完整生命周期：

- 申请人提交、处理人受理并完成；字符串工单 ID/日志 ID、列表不含 description、正文换行与时间线顺序；
- 编辑仅申请人本人待受理且不写日志；管理员对非本人工单编辑仍 403；
- 驳回空白原因 400、驳回原因 trim、取消与终态重复动作 409、各角色越权 403；
- 空白/超长标题、非法字典、过去日期 400；
- 处理人与管理员两个线程同时受理同一待受理单，恰一个成功，败者 403/409，时间线仅一条 accept；
- 管理员自建可编辑、处理人受理后管理员可代办完成；跨范围详情 403、不存在 404、非法 ID 400。

**仅对专用测试实例运行**，脚本不连接/清理数据库，不做生产兼容。准备：

1. 用一个可丢弃的专用库按 README 初始化三份 SQL；不要对共享库或生产库执行。测试实例临时关闭验证码，仅限本机或隔离网络，不把测试开关带入交付配置。
2. 基线已内置四名合成人员：`B0001` 管理员、`B0002` 申请人、`B0003` 处理人、`B0004` 主管，初始口令沿用公开占位值；专用测试实例可直接使用它们，不需要也不应写入真实账号。两个场景都不依赖人工预先绑定角色：`native_baseline_lifecycle.py` 通过管理员 HTTP 自行创建带 `E2E基线-` 前缀的临时部门、用户并绑定角色，`demo_ticket_lifecycle.py` 使用内置示例角色。
3. 环境变量（只存在当前 shell、本机私有环境或 CI 一次性 job，不入库）：

```bash
export E2E_BASE=http://127.0.0.1:18080
export E2E_CAPTCHA_DISABLED=1
export E2E_REQUESTER_USERNAME=B0002 E2E_REQUESTER_PASSWORD=<专用实例口令>
export E2E_HANDLER_USERNAME=B0003   E2E_HANDLER_PASSWORD=<专用实例口令>
export E2E_MANAGER_USERNAME=B0004   E2E_MANAGER_PASSWORD=<专用实例口令>
export E2E_ADMIN_USERNAME=B0001     E2E_ADMIN_PASSWORD=<专用实例口令>
export E2E_NEW_USER_PASSWORD=<仅专用实例的新建测试用户口令>
python e2e/run.py local -v
```

两个脚本都不写清理 SQL：原生场景创建带 `E2E基线-<时间戳>` 前缀的 2 个部门与 4 名用户，示例场景创建带 `E2E自动化-<时间戳>` 前缀的 6 张工单，全部保留在专用测试库供复核；重新初始化专用库或丢弃该测试库即可。不要把真实口令或带账号的环境文件提交到仓库。

CI 的 `local-e2e` job 每次用全新的 MySQL 8 / Redis 7 服务容器、一次性数据库与独立上传/日志目录运行两个场景；验证码关闭只写入该 disposable 数据库，后端不对外暴露也不需要生产凭据。

## 尚未自动化的边界

- 浏览器视觉与真实交互（五皮肤×亮暗、登录/首页/公告/锁屏、窄窗口、减少动效、表单键盘可达性）仍需人工回归，按 `doc/system-develop/regression-checklist.md` 执行并截图留证；本仓库未引入 Playwright/Cypress。
- `native_baseline_lifecycle.py` 已在真实 MySQL 上覆盖工号序列推进、科室/角色 Mapper 过滤与拼音排序的 HTTP 行为，但仍是端到端脚本而非 JUnit Testcontainers 集成测试；`DemoTicketPolicy/ServiceImpl` 与 `SysUserServiceImpl` 的 Mockito 单测不代替 SQL 执行证据，新增 Mapper 条件时应先登记对应 local 场景。
- 四容器 Compose 实跑与 Nginx 附件限制验收需要可用 Docker 守护进程，见 `doc/system-develop/deployment.md` 与 `go-live-checklist.md`。
- 模板两阶段初始化自测不在本入口重复：由 `.agents/hooks/check_template.py` 与 CI `template-selftest` 负责；`template-selftest` 还会在收尾后的临时副本中真实执行 Maven 与 npm 构建链。新项目由 `project-init/scripts/finalize_project.py --apply` 收尾后不再保留模板自测，其 `e2e/README.md` 由收尾资产改写为项目版本。
