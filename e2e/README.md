# e2e/ —— 慕斯工程门禁与端到端回归资产

这里不是临时脚本堆放处，而是慕斯工程治理的一部分：纯源码静态契约进入 CI，需要真实服务的场景由本地/验收环境运行并留下证据。新增或调整业务模块时同步维护本目录，不绕过失败断言。

## 分层与入口

```bash
python e2e/run.py static --list                 # 列出静态契约（改代码/提交前先看）
python e2e/run.py static                        # 全量静态契约，纯源码扫描，不连服务
python e2e/run.py static --only frontend_contract -v
python e2e/run.py local --list                  # 列真实服务场景与前置
```

退出码：0 全部通过；1 有失败、超时或前置不满足；2 用法错误。失败时完整输出在末尾回放，不闷掉。

### static 层（每次改动 / CI `repo-gate`）

| 脚本 | 守什么 |
|---|---|
| `version_contract.py` | 后端父 POM、前端 package、settings、releaseNotes 四处版本一致，CHANGELOG 有未发布或当前版本节 |
| `sql_contract.py` | 守 SQL 基线卫生、版本脚本幂等、内置人员与工号序列边界；接入业务后补充自己的表、字典、角色、菜单与授权规则 |
| `permission_contract.py` | 守 Controller `@PreAuthorize`、菜单 SQL、权限矩阵与前端权限引用的四方对账；尚无业务权限声明时如实跳过，接入后补全 |
| `frontend_contract.py` | 五皮肤键/主色/亮暗 SVG、徽记与登录背景、非默认皮肤选择器、加载 SVG 导出与 v-loading 注册、用户更新日志挂载点、组件解析与登录页公开配置边界 |
| `vue_sfc_check.cjs` | 借 `frontend/node_modules` 的 Vue 官方 `compiler-sfc` 编译模板，拦截缺结束标签、裸 `<template>`、注释提前闭合。先 `cd frontend && npm ci`；`--self-test` 验证检查有效 |

静态契约不需要后端、MySQL、Redis；但 `vue_sfc_check.cjs` 需要本地已装前端依赖，CI 负责安装。新增契约统一登记到 `run.py` 的 `STATIC_SUITE`，不要另起第二份清单。

`sql_contract.py`、`permission_contract.py` 的具体规则随仓库实际资产维护。接入自己的业务后应补充或改写这两份契约，并新增业务静态契约，不要留下空门禁。

### local 层（CI `local-e2e` / 冻结验收 / 真实服务回归）

CI 的 `local-e2e` job 会准备一次性 MySQL 8 / Redis 7、打包并启动后端，并运行 `run.py` 中已登记的场景；清单以 `python e2e/run.py local --list` 与测试报告为准，空清单时如实记录尚无场景。新的业务场景请按独立模块编写标准库 HTTP / 真库脚本并登记到 `run.py`，同时把 `ci.yml` 的 `local-e2e` 环境变量改为自己业务所需的测试工号，必要时补充建数或关闭验证码步骤。**仅对专用测试实例运行**，工号与口令只来自环境变量，不连接共享库或生产库，不把测试开关带入交付配置。

## 尚未自动化的边界

- 浏览器视觉与真实交互（五皮肤×亮暗、登录/首页/公告/锁屏、窄窗口、减少动效、表单键盘可达性）仍需人工回归，按 `doc/system-develop/regression-checklist.md` 执行并截图留证。
- 真实 MySQL 上登记的 HTTP 场景由 CI `local-e2e` 每次用全新服务容器运行；JUnit Testcontainers 形式的 Mapper 单元集成仍可后续补充，Mockito 单测不代替 SQL 执行证据。
- 四容器 Compose 实跑与 Nginx 附件限制验收需要可用 Docker 守护进程，见 `doc/system-develop/deployment.md` 与 `go-live-checklist.md`。
- 文档钩子与自测由 `.agents/hooks/` 与 CI `repo-gate` 负责；新增业务模块后应为其补充相应契约并在 `testing-strategy.md` 登记。
